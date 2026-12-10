import pandas as pd
import os
from pathlib import Path

"""This script converts the data for the CAM project into a table that is uploaded to GitHub"""

INPUT_WORKBOOK = "input_workbooks/CAM Example.xlsx"

# Helper function to create the directories you need
def add_directories():
    directories = ["data", "tests", "templates", "input_workbooks", "archive"]
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

def transform_data(df: pd.DataFrame):
    add_directories()
    df = df.astype(str)

    # these have to be the same length
    expected = ['Standard Number', 'Title', 'Issuing body', 'Progress', 'AI', 'Safety', 'Security', 'Communication and data sharing', 'Human factors', 'Simulation', 'Geospatial map services', 'Perception sensors', 'ADAS/AD functions', 'Terminology', 'Engineering and managment', 'url']
    cleaned_columns = ['Standard Number', 'Title', 'Issuing Body', 'Progress', 'A.I.', 'Safety', 'Security', 'Communication and Data sharing', 'Human factors', 'Simulation', 'Geospatial/ Map services', 'Perception / Sensors', 'ADAS/AD functions', 'Terminology', 'Engineering and Management', 'Link']

    if len(list(df.columns)) != len(expected):
        raise ValueError(f"Missing/additional columns found. Column length of workbook is '{len(list(df.columns))}' - expected length '{len(expected)}'")

    if list(df.columns) != expected and list(df.columns) != cleaned_columns:

        report = pd.DataFrame({
            "your columns": list(df.columns),
            "expected columns": expected
        })

        report.to_excel("report.xlsx", index=False)
        os.startfile("report.xlsx")

        raise ValueError(f"Workbook expected to have the following columns: {expected}")

    df.columns = cleaned_columns

    # unpivot columns
    df_unpivoted = pd.melt(df, id_vars=["Standard Number", "Title", "Progress", "Issuing Body", "Link"],
                           value_vars=['A.I.', 'Safety', 'Security', 'Communication and Data sharing', 'Human factors', 'Simulation', 'Geospatial/ Map services', 'Perception / Sensors', 'ADAS/AD functions', 'Terminology', 'Engineering and Management'],
                           var_name="Theme")

    df_unpivoted = df_unpivoted[df_unpivoted["value"] != "nan"]

    # Drop unpivoted value columns from melt step
    df_unpivoted = df_unpivoted.drop(columns=["value"])

    # make unique rows by concatenating themes by delimiter " | "
    df_finished = df_unpivoted.groupby(["Standard Number", "Title", "Progress", "Issuing Body", "Link"], as_index=False).agg({
        "Theme": " | ".join
    })

    df_finished = df_finished.fillna("").replace("nan", "")

    df_finished.to_excel("data/transformed_output.xlsx", index=False)

    return df_finished

def convert_to_html(df: pd.DataFrame):
    add_directories()
    df = df.astype(str)

    # open start of html template
    with open("templates/start_html.txt", "r") as file:
        html = file.read()

    for index, col in df.iterrows():

        if len(col["Link"]) > 0 and col["Link"] != "nan":
            anchor = f'<a href="{col["Link"]}" target="_blank">{col["Standard Number"]}</a>'
        else:
            anchor = f"{col["Standard Number"]}"

        html += f'''
        <tr>
            <td>{anchor}</td>
            <td>{col["Title"]}</td>
            <td>{col["Progress"]}</td>
            <td>{col["Issuing Body"]}</td>
            <td>{col["Theme"]}</td>
        </tr>
        '''

    html += '''
                    </tbody>
                </table>
            </body>
        </html>'''

    with open("CAM_MASTER.html", "w") as output_file:
        output_file.write(html)

if __name__ == '__main__':
    data = pd.read_excel(INPUT_WORKBOOK)
    data = transform_data(data)
    convert_to_html(data)