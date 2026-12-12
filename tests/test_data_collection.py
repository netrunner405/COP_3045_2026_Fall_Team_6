import pandas as pd
import pytest

from data_pipeline.data_collection import combine_datasets


def test_combine_datasets_normal() -> None:
    """Verify that valid datasets are merged correctly."""
    race_results = pd.DataFrame({
        "driverId": ["hamilton", "verstappen"],
        "season": [2024, 2024],
        "round": [1, 1],
        "points": [25, 18]
    })

    drivers = pd.DataFrame({
        "driverId": ["hamilton", "verstappen"],
        "driverName": ["Lewis Hamilton", "Max Verstappen"]
    })

    races = pd.DataFrame({
        "season": [2024],
        "round": [1],
        "raceName": ["Bahrain Grand Prix"]
    })

    result = combine_datasets(race_results, drivers, races)

    assert len(result) == 2
    assert result["driverName"].tolist() == [
        "Lewis Hamilton", "Max Verstappen"
    ]
    assert result["raceName"].tolist() == [
        "Bahrain Grand Prix", "Bahrain Grand Prix"
    ]
    assert result["points"].tolist() == [25, 18]




def test_combine_datasets_unmatched_driver() -> None:
    """Verify that race results with unmatched drivers are preserved."""
    race_results = pd.DataFrame({
        "driverId": ["hamilton", "unknown"],
        "season": [2024, 2024],
        "round": [1, 1],
        "points": [25, 18]
    })

    drivers = pd.DataFrame({
        "driverId": ["hamilton"],
        "driverName": ["Lewis Hamilton"]
    })

    races = pd.DataFrame({
        "season": [2024],
        "round": [1],
        "raceName": ["Bahrain Grand Prix"]
    })

    result = combine_datasets(race_results, drivers, races)

    assert len(result) == 2
    assert result["driverName"].iloc[0] == "Lewis Hamilton"
    assert pd.isna(result["driverName"].iloc[1])
    assert result["points"].tolist() == [25, 18]



def test_combine_datasets_missing_columns() -> None:
    """Verify that missing required columns raise an exception."""
    race_results = pd.DataFrame({
        "driverId": ["hamilton"],
        "season": [2024],
        "points": [25]
    })

    drivers = pd.DataFrame({
        "driverId": ["hamilton"],
        "driverName": ["Lewis Hamilton"]
    })

    races = pd.DataFrame({
        "season": [2024],
        "round": [1],
        "raceName": ["Bahrain Grand Prix"]
    })

    with pytest.raises(
        ValueError, match="Race results are missing required columns"
    ):
        combine_datasets(race_results, drivers, races)