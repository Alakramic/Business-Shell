"""Definicion de Perfiles de Ambito (TECH_IMPORT y CATERING_LOCAL) y alertas preset.

Un unico motor numerico opera sobre ambos perfiles parametrizados sin duplicar
ecuaciones ni logica de negocio.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@dataclass(frozen=True)
class BusinessProfile:
    """Perfil de ambito sectorial que parametriza el motor Business Shell."""

    profile_id: str
    name: str
    short_name: str
    sector: str
    description: str
    cost_driver_label: str
    monitored_variables: Tuple[str, ...]
    currency_label: str
    accepted_alert_sectors: Tuple[str, ...]
    default_eta: float
    default_capital: float
    default_weights: Tuple[float, float, float, float]
    dataset_filename: str


PROFILES: Dict[str, BusinessProfile] = {
    "TECH_IMPORT": BusinessProfile(
        profile_id="TECH_IMPORT",
        name="Caso A: Importador de Hardware y Tecnologia",
        short_name="Importador Hardware (TECH)",
        sector="TECH",
        description=(
            "Importadora de GPUs, memoria RAM y servidores de IA con compras en USD "
            "y comercializacion local en PEN. Alta sensibilidad a choques globales de "
            "semiconductores (TECH) y tipo de cambio (FX)."
        ),
        cost_driver_label="Costo Unitario de Importación Hardware (FOB GPUs/RAM × USD/PEN)",
        monitored_variables=(
            "Precio FOB de GPUs, RAM y servidores (USD)",
            "Tipo de cambio USD/PEN",
            "Restricciones de exportación y flete internacional",
        ),
        currency_label="PEN",
        accepted_alert_sectors=("TECH", "FX", "GLOBAL_MACRO"),
        default_eta=1.80000,
        default_capital=100000.0,
        default_weights=(0.30, 0.25, 0.20, 0.25),
        dataset_filename="tech_hardware_usd_pen.csv",
    ),
    "CATERING_LOCAL": BusinessProfile(
        profile_id="CATERING_LOCAL",
        name="Caso B: Catering y Eventos Presenciales",
        short_name="Catering Local (LOCAL_FOOD)",
        sector="LOCAL_FOOD",
        description=(
            "Empresa local de servicios presenciales de catering corporativo y social "
            "en PEN bajo contratos de precio cerrado. Exposicion nula a alertas TECH "
            "globales; sensible solo a insumos perecibles y logistica local."
        ),
        cost_driver_label="Costo Unitario por Plato / Comensal (Canasta Local en PEN)",
        monitored_variables=(
            "Insumos perecibles (carnes, vegetales y abarrotes)",
            "Transporte y logística urbana local",
            "Menaje, gas y personal eventual de eventos",
        ),
        currency_label="PEN",
        accepted_alert_sectors=("LOCAL_FOOD", "LOCAL_LOGISTICS", "MACRO_LOCAL"),
        default_eta=1.25000,
        default_capital=100000.0,
        default_weights=(0.55, 0.25, 0.15, 0.05),
        dataset_filename="catering_insumos_pen.csv",
    ),
}


PRESET_ALERTS: List[Dict[str, object]] = [
    {
        "alert_id": "ALT-2026-001",
        "sector": "TECH",
        "label": "Anuncio de restriccion y nueva generacion de GPUs (CEO NVIDIA)",
        "severity": 0.85,
        "volatility_multiplier": 1.80,
        "expected_shock_pct": 0.085,
        "half_life_days": 18,
        "timestamp": "2026-11-26T16:30:00Z",
    },
    {
        "alert_id": "ALT-2026-002",
        "sector": "FX",
        "label": "Volatilidad cambiaria USD/PEN por ajuste de tasas internacionales",
        "severity": 0.70,
        "volatility_multiplier": 1.55,
        "expected_shock_pct": 0.060,
        "half_life_days": 25,
        "timestamp": "2026-11-26T15:00:00Z",
    },
    {
        "alert_id": "ALT-2026-003",
        "sector": "LOCAL_FOOD",
        "label": "Paro de transporte agrario y alza de insumos perecibles locales",
        "severity": 0.78,
        "volatility_multiplier": 1.65,
        "expected_shock_pct": 0.075,
        "half_life_days": 14,
        "timestamp": "2026-11-26T14:15:00Z",
    },
    {
        "alert_id": "ALT-2026-004",
        "sector": "MACRO_LOCAL",
        "label": "Ajuste estacional de fletes y logistica urbana local",
        "severity": 0.45,
        "volatility_multiplier": 1.30,
        "expected_shock_pct": 0.040,
        "half_life_days": 21,
        "timestamp": "2026-11-26T12:00:00Z",
    },
]


def get_profile(profile_id: str) -> BusinessProfile:
    """Retorna el perfil solicitado o lanza KeyError controlado."""
    key = profile_id.strip().upper()
    if key not in PROFILES:
        valid = ", ".join(PROFILES.keys())
        raise KeyError(f"Perfil '{profile_id}' no reconocido. Opciones validas: {valid}.")
    return PROFILES[key]


def evaluate_alert_applicability(
    profile: BusinessProfile,
    alert_sector: str | None,
) -> Tuple[bool, str]:
    """Determina si una alerta externa aplica al ambito sectorial del perfil."""
    if alert_sector is None:
        return False, "Sin alerta externa activa"

    normalized = alert_sector.strip().upper()
    if normalized in profile.accepted_alert_sectors:
        return True, f"Alerta sectorial '{normalized}' aceptada por el perfil {profile.profile_id}"

    return False, "Sector no aplicable al ambito seleccionado"


def load_profile_dataset(profile: BusinessProfile) -> Tuple[List[str], List[float]]:
    """Carga la serie historica determinista offline desde backend/data/."""
    csv_path = DATA_DIR / profile.dataset_filename
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset base no encontrado: {csv_path}")

    dates: List[str] = []
    values: List[float] = []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            dates.append(str(row["date"]).strip())
            values.append(float(row["value"]))
    return dates, values
