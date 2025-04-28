"""Example recipe"""

from distributed import Client
import dask
import numpy as np
from virtualizarr import open_virtual_dataset

client = Client()
client


years = np.arange(1993, 2024 + 1)
months = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
input_urls = [
    f"https://data-dataref.ifremer.fr/ww3/GLOBMULTI_ERA5_GLOBCUR_01/GLOB-30M/{year}/FIELD_NC/LOPS_WW3-GLOB-30M_{year}{month}.nc"
    for year in years
    for month in months
]


@dask.delayed
def open_vds(url):
    return open_virtual_dataset(url)


vds_res = [open_vds(url) for url in input_urls]


# ds = xr.open_mfdataset(
#     input_urls, chunks={}, parallel=True, coords='minimal', data_vars='minimal', compat='override'
# )

# # Note: Chunking your dataset is important for your analysis use case! ie. time-series vs spatial analysis
# # A good rule of thumb 100MB chunk sizes.

# ds = ds.chunk({'time': 10, 'lat': 180, 'lon': 360})

# # Good practice is trying to build a smaller Zarr from a subset of your inputs files for testing.
# # Note: This writes to leap-scratch. Once we all feel good about the recipe, we can write to leap-persistant.
# ds.to_zarr(
#     'gs://leap-scratch/<your_user_name>/<dataset_name.zarr>',
#     zarr_format=3,
#     consolidated=False,
#     mode='w',
# )
