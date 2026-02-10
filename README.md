# Company Entity Resolution Project

## Project Overview
The goal of this project is to match company records between two different datasets based on their names and physical locations. The final output is a merged dataset containing unique companies from Dataset 1, their corresponding matches from Dataset 2, and a detailed list of locations including overlapping ones.

## Technical Approach

### 1. Data Loading and Environment
- Data is loaded using Python and Pandas.
- File paths are handled using the `os` library (relative paths) to ensure the script is portable and runs in any environment without manual path configuration.

### 2. Normalization and Transformation
To ensure high matching accuracy, the following transformations were applied:
- **Names:** Company names were normalized by converting to lowercase and stripping leading/trailing whitespace.
- **Address Consolidation:** In both datasets, fragmented address fields (Street, City, Province, Zip) were concatenated into a single "raw address" string.
- **De-duplication:** Companies were grouped by their normalized names, and all unique addresses found for a company were aggregated into a Python `list`.

### 3. Matching Logic
- **Entity Linkage:** Records were matched using a `left join` on the normalized company name.
- **Address Overlap Detection:** To find overlapping locations, I used a custom matching function. 
- **Normalization with Regex:** For the address comparison, I used regular expressions (developed with the assistance of AI tools to optimize for the time limit) to strip noisesuch as "St", "Ave", "Canada".
- **Sub-string Matching:** Instead of strict equality, a sub-string search was implemented to account for varying levels of detail between the two data sources.

### 4. Calculated Metrics
The following metrics were derived from the final merged dataset:
- **Match Rate:** Percentage of Dataset 1 companies successfully paired with a record in Dataset 2.
- **Unmatched Rate:** Percentage of companies with no corresponding record in the second dataset.
- **One-to-Many Matches:** Percentage of companies that associated with multiple distinct locations in Dataset 2.

## Project Structure
- `matching_pipeline.py`: The main Python script containing the ETL and matching logic.
- `data/`: Directory containing the source CSV files.
- `output/`: Directory where the final `matching_results.csv` is generated.