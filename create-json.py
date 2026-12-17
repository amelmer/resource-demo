import pandas as pd
import geopandas as gpd
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
import matplotlib.pyplot as plt

# set up geocoder 
geolocator = Nominatim(user_agent='allison.elmer@cookcountyil.gov')
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=2)

# clean form responses
test_data = pd.read_excel('data-for-geocoding/test-data.xlsx')
test_data = test_data.drop(columns=['ID', 'Start time', 'Completion time', 'Email', 'Name'])
test_data.columns = ['org_name', 'include', 'description', 'email', 'phone', 'community_areas', 'suburbs', 'include_hq', 'hq', 'include_satellites', 
                     'sat_1', 'sat_2', 'sat_3', 'sat_4', 'sat_5', 'sat_6', 'sat_7', 'sat_8', 'sat_9', 'sat_10']

orgs_to_include = test_data[test_data['include'] == 'Yes']
orgs_to_include = orgs_to_include.drop(columns=['include', 'include_hq', 'include_satellites'])
addresses_to_map = orgs_to_include.melt(id_vars=['org_name', 'description', 'email', 'phone', 'community_areas', 'suburbs'], var_name='address_type', value_name='address')
addresses_to_map = addresses_to_map.dropna(subset='address')
addresses_to_map.address_type = addresses_to_map.address_type.apply(lambda x: 'satellite' if 'sat' in x else x)

# geocode provided addresses
addresses_to_map['geocode'] = addresses_to_map['address'].apply(geocode)
addresses_to_map['lat'] = addresses_to_map['geocode'].apply(lambda loc: loc.latitude if loc else None)
addresses_to_map['long'] = addresses_to_map['geocode'].apply(lambda loc: loc.longitude if loc else None)
addresses_to_map = addresses_to_map.drop(columns=['geocode'])
addresses_geo = gpd.GeoDataFrame(addresses_to_map, geometry=gpd.points_from_xy(addresses_to_map['long'], addresses_to_map['lat']), crs='EPSG:4326')

# load neighborhood boundaries
neighborhoods = gpd.read_file('data-for-geocoding/municipalities_ca.geojson')
addresses_geo = addresses_geo.to_crs(neighborhoods.crs)

# assign neighborhood to address
final_addresses = gpd.sjoin(addresses_geo, neighborhoods, how='left', predicate='within')
final_addresses = final_addresses[['org_name', 'description', 'email', 'phone', 'community_areas', 'suburbs', 'address_type', 'address', 'area', 'geometry']]

# export to js
addresses_json = final_addresses.to_json()

with open('grantees.js', 'w', encoding='utf-8') as f:
    f.write(f"var grantees = {addresses_json};")