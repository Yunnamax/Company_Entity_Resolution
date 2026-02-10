import pandas as pd
import os

# Load the datasets
base_path = os.path.dirname(__file__)
file1_path = os.path.join(base_path, 'data', 'company_dataset_1.csv')
file2_path = os.path.join(base_path, 'data', 'company_dataset_2.csv')

df1 = pd.read_csv(file1_path)
df2 = pd.read_csv(file2_path)

#Create unique company_name list from the first dataset
df1['custname_clean'] = df1['custname'].str.lower().str.strip()
unique_company_names = df1['custname_clean'].unique()

#Create column list that relate to address in the first dataset
addr_columns1 = ['sStreet1', 'sStreet2', 'sCity', 'sProvState', 'sCountry', 'sPostalZip']

#Glue the address columns together to create a full address in the first dataset 
def join_address1(row):
    parts = [str(row[col]).strip() for col in addr_columns1 if pd.notna(row[col])]
    
    parts = [p for p in parts if p.lower() != 'nan' and p != '']
    
    return ", ".join(parts)

#Add the full_address column to the first  dataset
df1['full_address_raw'] = df1.apply(join_address1, axis=1)
df1['full_address_clean'] = df1['full_address_raw'].str.lower().str.strip()
#Aggregate full address to the first dataset
df1_locations = df1.groupby('custname_clean')['full_address_clean'].apply(lambda x: list(set(x))).reset_index()
df1_locations.columns = ['custname_clean', 'locations_d1']



###Repeat the similar process for the second dataset:

#Create unique company_name list from the first dataset
df2['custname_clean'] = df2['custname'].str.lower().str.strip()
unique_company_names = df2['custname_clean'].unique()

#Create column list that relate to address in the second dataset
addr_columns2 = ['address1', 'address2', 'address3', 'city', 'country', 'state', 'zip']

#Glue the address columns together to create a full address in the second dataset 
def join_address2(row):
    parts = [str(row[col]).strip() for col in addr_columns2 if pd.notna(row[col])]
    
    parts = [p for p in parts if p.lower() != 'nan' and p != '']
    
    return ", ".join(parts)

#Add the full_address column to the second dataset
df2['full_address_raw'] = df2.apply(join_address2, axis=1)
df2['full_address_clean'] = df2['full_address_raw'].str.lower().str.strip()

#Aggregate full address to the second dataset
df2_locations = df2.groupby('custname_clean')['full_address_clean'].apply(lambda x: list(set(x))).reset_index()
df2_locations.columns = ['custname_clean', 'locations_d2']

# Creating result_df with matching records from Dataset 2
result_df = pd.merge(df1_locations, df2_locations, on='custname_clean', how='left')

# Finf overlapping addresses between the two datasets
def simple_clean(text):
    if not isinstance(text, str): 
        return ""
    text = text.lower()
    clean_text = "".join(filter(str.isalnum, text))
    for word in ['canada', 'ontario', 'on', 'street', 'st', 'avenue', 'ave', 'road', 'rd']:
        clean_text = clean_text.replace(word, '')
    return clean_text


def get_overlap(row):
    if not isinstance(row['locations_d2'], list) or not isinstance(row['locations_d1'], list):
        return []
    
    overlap = []
    for loc1 in row['locations_d1']:
        clean_loc1 = simple_clean(loc1)
        if not clean_loc1:
            continue
        
        for loc2 in row['locations_d2']:
            clean_loc2 = simple_clean(loc2)
            if clean_loc1 in clean_loc2 or clean_loc2 in clean_loc1:
                overlap.append(loc1)
                break
                
    return list(set(overlap))

result_df['overlapping_locations'] = result_df.apply(get_overlap, axis=1)


#Calculate key metrics
# 1. Match rate: % of companies from D1 that found a match in D2
total_d1 = len(result_df)

# Count rows where locations_d2 is not empty (meaning the merge was successful)
matched_count = result_df['locations_d2'].notna().sum()
match_rate = (matched_count / total_d1) * 100

# 2. Unmatched records: % of companies without a match
unmatched_count = result_df['locations_d2'].isna().sum()
unmatched_rate = (unmatched_count / total_d1) * 100

# 3. One-to-many matches: % of companies that have more than one location in D2
# We check the length of the list in the locations_d2 column
def is_one_to_many(loc_list):
    if isinstance(loc_list, list) and len(loc_list) > 1:
        return True
    return False

one_to_many_count = result_df['locations_d2'].apply(is_one_to_many).sum()
one_to_many_rate = (one_to_many_count / total_d1) * 100

# Print results
print(f"Key metrics calculated:")
print(f"Match Rate: {match_rate:.2f}%")
print(f"Unmatched Rate: {unmatched_rate:.2f}%")
print(f"One-to-Many Matches (D2): {one_to_many_rate:.2f}%")

# Save result to CSV file
output_path = os.path.join(base_path, 'output', 'matching_results.csv')
os.makedirs(os.path.dirname(output_path), exist_ok=True)
result_df.to_csv(output_path, index=False)

#print(df1_locations.head())
#print(df2_locations.head())




