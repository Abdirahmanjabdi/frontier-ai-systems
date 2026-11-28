"""A deliberately small baseline. Its job is to be a correct yardstick, not to be clever.

Rules it enforces:
  * Split by time, never by random shuffle. Rows are sorted by date across tickers.
  * Embargo: drop ``HORIZON`` days between train and test, because a train label at day t
    looks forward to t + HORIZON and would overlap the test window.
  * Normalization statistics come from the train split only.
  * Report information coefficient (correlation of prediction and outcome), the metric a
    quant desk actually reads, alongside MSE.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import torch
from torch import nn

from frontier.pit.pipeline import HORIZON, Row

F32 = npt.NDArray[np.float32]


@dataclass(frozen=True)
class Metrics:
    train_mse: float
    test_mse: float
    test_ic: float
    n_train: int
    n_test: int
    epochs: int


def time_split(
    rows: Sequence[Row], test_frac: float = 0.2, embargo: int = HORIZON
) -> tuple[list[Row], list[Row]]:
    days = sorted({r[1] for r in rows})
    cut = days[int(len(days) * (1 - test_frac))]
    train_rows = [r for r in rows if r[1] < cut - embargo]
    test_rows = [r for r in rows if r[1] >= cut]
    return train_rows, test_rows


def _xy(rows: Sequence[Row]) -> tuple[F32, F32]:
    arr = np.asarray([r[2:] for r in rows], dtype=np.float32)
    return arr[:, :-1], arr[:, -1:]


def train(rows: Sequence[Row], *, epochs: int = 20, seed: int = 0, lr: float = 1e-3) -> Metrics:
    torch.manual_seed(seed)
    train_rows, test_rows = time_split(rows)
    x_tr, y_tr = _xy(train_rows)
    x_te, y_te = _xy(test_rows)

    mu, sd = x_tr.mean(axis=0), x_tr.std(axis=0) + 1e-8
    y_scale = float(y_tr.std()) + 1e-8
    xt = torch.from_numpy((x_tr - mu) / sd)
    yt = torch.from_numpy(y_tr / y_scale)
    xe = torch.from_numpy((x_te - mu) / sd)

    model = nn.Sequential(nn.Linear(xt.shape[1], 32), nn.ReLU(), nn.Linear(32, 1))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    gen = torch.Generator().manual_seed(seed)

    for _ in range(epochs):
        model.train()
        for idx in torch.split(torch.randperm(len(xt), generator=gen), 256):
            opt.zero_grad(set_to_none=True)
            loss = loss_fn(model(xt[idx]), yt[idx])
            loss.backward()
            opt.step()

    model.eval()
    with torch.no_grad():
        p_tr = model(xt).numpy() * y_scale
        p_te = model(xe).numpy() * y_scale
    ic = float(np.corrcoef(p_te.ravel(), y_te.ravel())[0, 1])
    return Metrics(
        train_mse=float(np.mean((p_tr - y_tr) ** 2)),
        test_mse=float(np.mean((p_te - y_te) ** 2)),
        test_ic=ic,
        n_train=len(train_rows),
        n_test=len(test_rows),
        epochs=epochs,
    )
