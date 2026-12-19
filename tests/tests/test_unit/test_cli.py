from argparse import ArgumentParser
from pathlib import Path

import pytest

from brainreg.core.cli import (
    misc_parse,
    prep_registration,
    register_cli_parser,
    registration_options_parse,
)


def test_prep_registration_different_names(mocker):
    """Check that additional channel names are returned, when unique."""
    args = mocker.Mock()
    args.brainreg_directory = Path.home()  # This just needs to exist
    args.additional_images = [
        Path.home() / "additional_channel_0",
        Path.home() / "additional_channel_1",
    ]

    _, additional_channel_outputs = prep_registration(args)
    assert "additional_channel_0" in additional_channel_outputs
    assert "additional_channel_1" in additional_channel_outputs


def test_additional_channels_same_name_different_parent_name(mocker):
    """
    Check that parent folder name is part of keys returned
    if additional channel names are not unique.
    """
    args = mocker.Mock()
    args.brainreg_directory = Path.home()  # This just needs to exist
    args.additional_images = [
        Path.home() / "folder_0/duplicate_name",
        Path.home() / "folder_1/duplicate_name",
    ]

    _, additional_channel_outputs = prep_registration(args)
    assert "folder_1_duplicate_name" in additional_channel_outputs.keys()
    assert "folder_1_duplicate_name" in additional_channel_outputs.keys()


def test_prep_registration_same_name_same_parent_name(mocker):
    """Check that error is thrown if both
    parent and additional channel name are non-unique.
    """
    args = mocker.Mock()
    args.brainreg_directory = Path.home()  # This just needs to exist
    args.additional_images = [
        str(Path.home() / "duplicate_name"),
        str(Path.home() / "duplicate_name"),
    ]

    with pytest.raises(
        AssertionError,
        match=".*ensure additional channels have a unique "
        + "combination of name and parent folder.*",
    ):
        prep_registration(args)


@pytest.fixture
def registration_parser():
    return registration_options_parse(ArgumentParser())


def test_registration_options_defaults(registration_parser):
    args = registration_parser.parse_args([])

    assert args.save_original_orientation is False
    assert args.brain_geometry == "full"


@pytest.mark.parametrize("flag", ["--brain-geometry", "--brain_geometry"])
def test_registration_options_brain_geometry_spellings(
    registration_parser, flag
):
    args = registration_parser.parse_args(
        ["--save-original-orientation", flag, "hemisphere_l"]
    )

    assert args.save_original_orientation is True
    assert args.brain_geometry == "hemisphere_l"


def test_registration_options_reject_unknown_geometry(registration_parser):
    with pytest.raises(SystemExit):
        registration_parser.parse_args(["--brain-geometry", "quarter"])


def test_registration_options_combine_with_misc_options():
    """Both groups fit on one parser, with each flag defined once."""
    parser = misc_parse(registration_options_parse(ArgumentParser()))

    args = parser.parse_args(["--debug", "--save-original-orientation"])

    assert args.debug is True
    assert args.save_original_orientation is True


def test_register_cli_parser_groups_registration_options():
    parser = register_cli_parser()
    groups = {
        group.title: {action.dest for action in group._group_actions}
        for group in parser._action_groups
    }

    assert groups["Registration options"] == {
        "save_original_orientation",
        "brain_geometry",
    }
    assert not groups["Misc options"] & groups["Registration options"]
