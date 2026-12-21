"""
Tensor plumbing between NumPy arrays and the training loop.

Every model in leagueml/models/ reads its inputs *by name* from a dict of
tensors -- the MLP reads batch["x"], the embedding model reads
batch["champion"], batch["items"] and so on, and the training loop only ever
touches batch["y"]. This module is what turns a dict of equal-length arrays
into that. PyTorch's default collate function already stacks dicts of tensors
key by key, so no custom collate is needed while every input is a fixed-width
rectangle -- which, with items padded to 6 slots and a fixed frame count, all
of this project's inputs are.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import numpy as np
import torch
from torch.utils.data import Dataset


def _as_tensor(name: str, values) -> torch.Tensor:
    # Pseudocode:
    #   array = np.asarray(values)
    #   name == "y"          -> float32 tensor (BCEWithLogitsLoss wants float targets)
    #   integer dtype array  -> int64 tensor   (nn.Embedding requires "long" ids)
    #   anything else        -> float32 tensor
    #   (torch.from_numpy(array.astype(...)))
    raise NotImplementedError("_as_tensor")


class DictDataset(Dataset):
    """Rows of several equal-length arrays, served as a dict of tensors.

        ds = DictDataset(x=X, y=y)              # the MLP
        ds = DictDataset(**encode_ids(...))     # the embedding models (#FEAT-2)
        ds[0] -> {"x": tensor([...]), "y": tensor(1.)}
    """

    def __init__(self, **arrays) -> None:
        # Pseudocode:
        #   no "y" key -> ValueError("a DictDataset needs a 'y' array ...")
        #   lengths = {name: len(values)}; not all equal -> ValueError naming them
        #   self.tensors = {name: _as_tensor(name, values)}
        #   self._n = the shared length
        raise NotImplementedError("DictDataset.__init__")

    def __len__(self) -> int:
        # Pseudocode: return self._n
        raise NotImplementedError("DictDataset.__len__")

    def __getitem__(self, i: int) -> dict[str, torch.Tensor]:
        # Pseudocode: {name: tensor[i] for every tensor}
        raise NotImplementedError("DictDataset.__getitem__")

    def subset(self, indices) -> "DictDataset":
        """The rows at `indices` -- how the train/val/test splits are applied."""
        # Pseudocode:
        #   idx = indices as a long tensor
        #   out = DictDataset.__new__(DictDataset)   (skips __init__'s checks)
        #   out.tensors = {name: tensor[idx]}; out._n = len(idx); return out
        raise NotImplementedError("DictDataset.subset")
