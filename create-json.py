import pandas as pd
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

geolocator = Nominatim(user_agent='allison.elmer@cookcountyil.gov')
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=2)

test_data = pd.read_excel('test-data.xlsx')
test_data = test_data.drop(columns=['ID', 'Start time', 'Completion time', 'Email', 'Name'])
test_data.columns = ['org_name', 'include', 'description', 'email', 'phone', 'community_areas', 'suburbs', 'include_hq', 'hq', 'include_satellites', 
                     'sat_1', 'sat_2', 'sat_3', 'sat_4', 'sat_5', 'sat_6', 'sat_7', 'sat_8', 'sat_9', 'sat_10']

orgs_to_include = test_data[test_data['include'] == 'Yes']
orgs_to_include = orgs_to_include.drop(columns=['include', 'include_hq', 'include_satellites'])
addresses_to_map = orgs_to_include.melt(id_vars=['org_name', 'description', 'email', 'phone', 'community_areas', 'suburbs'], var_name='address_type', value_name='address')
addresses_to_map = addresses_to_map.dropna(subset='address')
addresses_to_map.address_type = addresses_to_map.address_type.apply(lambda x: 'satellite' if 'sat' in x else x)
addresses_to_map['geocode'] = addresses_to_map['address'].apply(geocode)
addresses_to_map['lat'] = addresses_to_map['geocode'].apply(lambda loc: loc.latitude if loc else None)
addresses_to_map['long'] = addresses_to_map['geocode'].apply(lambda loc: loc.longitude if loc else None)
addresses_to_map = addresses_to_map.drop(columns=['geocode'])
print(addresses_to_map)

