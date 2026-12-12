
"""Unit tests for the Formula 1 exploratory data analysis module."""

from pathlib import Path

import pandas as pd
import pytest

from analytics import RaceAnalysis, load_data


@pytest.fixture
def sample_data() -> pd.DataFrame:
    """Create a small F1 dataset for testing."""
    return pd.DataFrame({
        "season": [2024, 2024, 2024],
        "driverId": ["hamilton", "hamilton", "verstappen"],
        "constructorId": ["mercedes", "mercedes", "red_bull"],
        "driverName": [
            "Lewis Hamilton",
            "Lewis Hamilton",
            "Max Verstappen"
        ],
        "constructorName": ["Mercedes", "Mercedes", "Red Bull"],
        "points": [25, 18, 15],
        "grid": [1, 3, 4],
        "position": [1, 2, 3],
        "laps": [50, 50, 50],
        "nationality": ["British", "British", "Dutch"],
        "status": ["Finished", "Finished", "Finished"]
    })


# Tests for load_data()


def test_load_valid_csv(
    tmp_path: Path, sample_data: pd.DataFrame
) -> None:
    """Test loading a valid CSV dataset."""
    # Arrange
    file_path = tmp_path / "valid_data.csv"
    sample_data.to_csv(file_path, index=False)

    # Act
    result = load_data(file_path)

    # Assert
    pd.testing.assert_frame_equal(result, sample_data)


def test_load_single_record(
    tmp_path: Path, sample_data: pd.DataFrame
) -> None:
    """Test loading a CSV containing only one record."""
    # Arrange
    file_path = tmp_path / "single_record.csv"
    sample_data.head(1).to_csv(file_path, index=False)

    # Act
    result = load_data(file_path)

    # Assert
    assert len(result) == 1
    assert result.iloc[0]["points"] == 25


def test_load_headers_only(tmp_path: Path) -> None:
    """Test rejection of a CSV containing headers but no records."""
    # Arrange
    file_path = tmp_path / "headers_only.csv"
    file_path.write_text("driverName,points\n")

    # Act and Assert
    with pytest.raises(ValueError, match="Dataset contains no records"):
        load_data(file_path)


def test_load_missing_file(tmp_path: Path) -> None:
    """Test handling of a nonexistent CSV file."""
    # Arrange
    file_path = tmp_path / "missing.csv"

    # Act and Assert
    with pytest.raises(FileNotFoundError, match="Cleaned dataset not found"):
        load_data(file_path)


def test_load_empty_file(tmp_path: Path) -> None:
    """Test handling of a completely empty CSV file."""
    # Arrange
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    # Act and Assert
    with pytest.raises(ValueError, match="Unable to read dataset"):
        load_data(file_path)


def test_load_invalid_encoding(tmp_path: Path) -> None:
    """Test handling of an incorrectly encoded CSV file."""
    # Arrange
    file_path = tmp_path / "invalid_encoding.csv"
    file_path.write_bytes(b"\xff\xfe\xff")

    # Act and Assert
    with pytest.raises(ValueError, match="Unable to read dataset"):
        load_data(file_path)


# Tests for performance_summary()


def test_driver_performance_summary(
    sample_data: pd.DataFrame
) -> None:
    """Test calculation of driver performance statistics."""
    # Arrange
    analysis = RaceAnalysis(sample_data)

    # Act
    result = analysis.performance_summary("driverName")

    # Assert
    assert len(result) == 2
    assert result.iloc[0]["driverName"] == "Lewis Hamilton"
    assert result.iloc[0]["race_entries"] == 2
    assert result.iloc[0]["total_points"] == 43
    assert result.iloc[0]["average_points"] == 21.5
    assert result.iloc[0]["average_starting_position"] == 2.0


def test_constructor_performance_summary(
    sample_data: pd.DataFrame
) -> None:
    """Test calculation of constructor performance statistics."""
    # Arrange
    analysis = RaceAnalysis(sample_data)

    # Act
    result = analysis.performance_summary("constructorName")

    # Assert
    assert len(result) == 2
    assert result.iloc[0]["constructorName"] == "Mercedes"
    assert result.iloc[0]["total_points"] == 43
    assert result.iloc[1]["constructorName"] == "Red Bull"
    assert result.iloc[1]["total_points"] == 15


def test_single_entry_zero_points(
    sample_data: pd.DataFrame
) -> None:
    """Test performance statistics for one entry with zero points."""
    # Arrange
    single_entry = sample_data.head(1).copy()
    single_entry["points"] = 0
    analysis = RaceAnalysis(single_entry)

    # Act
    result = analysis.performance_summary("driverName")

    # Assert
    assert len(result) == 1
    assert result.iloc[0]["race_entries"] == 1
    assert result.iloc[0]["total_points"] == 0
    assert result.iloc[0]["average_points"] == 0


def test_invalid_grouping_column(
    sample_data: pd.DataFrame
) -> None:
    """Test rejection of an unsupported grouping column."""
    # Arrange
    analysis = RaceAnalysis(sample_data)

    # Act and Assert
    with pytest.raises(
        ValueError,
        match="Column must be driverName or constructorName"
    ):
        analysis.performance_summary("invalid_column")
