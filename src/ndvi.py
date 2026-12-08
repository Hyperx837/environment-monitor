import numpy as np
from numpy.typing import NDArray

from config import NDVI_MODERATE_MAX, NDVI_SPARSE_MAX


class NDVIResult:
    def __init__(
        self,
        rng: np.random.Generator,
        days: int,
        pixels: int,
        mean_ndvi: float,
    ) -> None:
        if days < 1 or pixels < 1:
            raise ValueError("days and pixels must both be positive.")

        pixel_ndvi = np.clip(
            rng.normal(mean_ndvi, 0.14, size=(days, pixels)), -0.2, 0.9
        )
        reflectance = rng.uniform(0.25, 0.85, size=(days, pixels))
        self.nir: NDArray[np.float64] = reflectance * (1.0 + pixel_ndvi) / 2.0
        self.red: NDArray[np.float64] = reflectance * (1.0 - pixel_ndvi) / 2.0

        denominator = self.nir + self.red
        values = np.divide(
            self.nir - self.red,
            denominator,
            out=np.zeros_like(denominator, dtype=np.float64),
            where=denominator != 0,
        )
        self.daily_mean: NDArray[np.float64] = np.mean(values, axis=1)
        self.mean = float(np.mean(values))
        self.minimum = float(np.min(values))
        self.maximum = float(np.max(values))

        if self.mean < NDVI_SPARSE_MAX:
            self.vegetation_status = "Sparse vegetation"
        elif self.mean < NDVI_MODERATE_MAX:
            self.vegetation_status = "Moderate vegetation"
        else:
            self.vegetation_status = "Dense vegetation"
