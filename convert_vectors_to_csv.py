import glob, os
import argparse, pandas as pd

FILENAME_MAP = {
    "congruent_correct": "congruent.csv",
    "incongruent_correct": "incon.csv",
    "neutral_correct": "neutral.csv",
    "nogo_inhbt": "nogo.csv",
    "error": "error.csv",
}


def _get_parser():
    """Returns arguments passed to script."""
    parser = argparse.ArgumentParser(
        description="Converting flanker text vector to individual csv files (one csv file per trail type)."
    )
    parser.add_argument(
        "--vector_dir",
        required=True,
        help="Base directory containing the flanker vector text files.",
    )
    parser.add_argument(
        "--out_dir",
        required=True,
        help="Directory where the outputs (individual csv files for each trail type and subject will be stored).",
    )

    return parser


def extract_text(text_file: str) -> list[str]:
    """
    Extracts contents from a text file.

    Parameters
    ----------
    text_file: :obj:`str`
        Full path to file a text file.

    Returns
    -------
    list[str]
        A list where each element is a line of text.
    """
    with open(text_file, "r") as text_file:
        text_lines = text_file.readlines()

    return text_lines


def extract_trail_info(text_lines: list[str]) -> dict[str, list[float]]:
    """
    Extracts the name and onset values from each line

    Parameters
    ----------
    text_lines: :obj: `list[str]`
        A list where each element is a line of text.

    Returns
    -------
    dict[str, list[float]]
        A mapping of the trail type (e.g. "congruent", "incongruent", etc) and
        onset values.
    """
    trail_dict = {}
    for line in text_lines:
        # Splitting on whitespace
        split_line = line.split(" ")
        trail_type = split_line[0].removesuffix(":")
        trail_onsets = [val for val in split_line if val.replace(".", "").isdigit()]
        trail_onsets = [float(val) for val in trail_onsets]
        trail_dict[trail_type] = trail_onsets

    return trail_dict


def main(vector_dir: str, out_dir: str):
    """
    Main function that calls helper functions to extract text and trail type
    information.
    """
    # Assumes all text files at the first-level of each folder
    vector_text_files = glob.glob(os.path.join(vector_dir, "*.txt"))

    csv_dir = os.path.join(out_dir, "csv")
    if not os.path.exists(csv_dir):
        os.makedirs(csv_dir, exist_ok=True)

    for text_file in vector_text_files:
        # Peculiar issue where these are combining properly
        sub_dir = os.path.join(
            csv_dir, os.path.basename(text_file).removesuffix(".txt")
        )
        if not os.path.exists(sub_dir):
            os.makedirs(sub_dir, exist_ok=True)
        # Get the text and the trail type information
        text_lines = extract_text(text_file)
        trail_dict = extract_trail_info(text_lines)

        # Lists are different lengths so can't add all to dataframe
        for key in trail_dict:
            df = pd.DataFrame(trail_dict[key])
            out_file = FILENAME_MAP[key]
            df.to_csv(
                path_or_buf=os.path.join(sub_dir, out_file), index=False, header=False
            )


def _main():
    """
    Internal function that extracts the arguments passed to the flags and passes them to the
    main function as keyword arguments.
    """
    option = _get_parser().parse_args()
    kwargs = vars(option)
    main(**kwargs)


if __name__ == "__main__":
    _main()
