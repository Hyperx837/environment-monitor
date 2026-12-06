from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from ..config import NDVI_MODERATE_MAX, NDVI_SPARSE_MAX

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class NDVIResult:
    nir: FloatArray
    red: FloatArray
    daily_mean: FloatArray
    mean: float
    minimum: float
    maximum: float
    vegetation_status: str


def classify_vegetation(mean_ndvi: float) -> str:
    if mean_ndvi < NDVI_SPARSE_MAX:
        return "Sparse vegetation"
    if mean_ndvi < NDVI_MODERATE_MAX:
        return "Moderate vegetation"
    return "Dense vegetation"


def calculate_ndvi(nir: FloatArray, red: FloatArray) -> FloatArray:
    if nir.shape != red.shape:
        raise ValueError("NIR and red arrays must have matching shapes.")
    denominator = nir + red
    return np.divide(
        nir - red,
        denominator,
        out=np.zeros_like(denominator, dtype=np.float64),
        where=denominator != 0,
    )


def generate_ndvi(
    rng: np.random.Generator,
    days: int,
    pixels: int,
    mean_ndvi: float,
) -> NDVIResult:
    if days < 1 or pixels < 1:
        raise ValueError("days and pixels must both be positive.")

    pixel_ndvi = np.clip(
        rng.normal(mean_ndvi, 0.14, size=(days, pixels)), -0.2, 0.9
    )
    reflectance = rng.uniform(0.25, 0.85, size=(days, pixels))
    nir = reflectance * (1.0 + pixel_ndvi) / 2.0
    red = reflectance * (1.0 - pixel_ndvi) / 2.0
    values = calculate_ndvi(nir, red)
    overall_mean = float(np.mean(values))

    return NDVIResult(
        nir=nir,
        red=red,
        daily_mean=np.mean(values, axis=1),
        mean=overall_mean,
        minimum=float(np.min(values)),
        maximum=float(np.max(values)),
        vegetation_status=classify_vegetation(overall_mean),
    )
