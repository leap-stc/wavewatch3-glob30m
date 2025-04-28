"""Example recipe"""

from distributed import Client
import numpy as np
import xarray as xr
from obstore.store import S3Store
from zarr.storage import ObjectStore
import fsspec

# attempt on large leap machine (16 core)
client = Client(n_workers=16)
print(client.dashboard_link)

fs = fsspec.filesystem("https")

years = np.arange(1993, 2024 + 1)
months = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
input_urls = [
    fs.open(
        f"https://data-dataref.ifremer.fr/ww3/GLOBMULTI_ERA5_GLOBCUR_01/GLOB-30M/{year}/FIELD_NC/LOPS_WW3-GLOB-30M_{year}{month}.nc"
    )
    for year in years
    for month in months
]


# big open_mfdataset! Needs a large machine for this approach.
ds = xr.open_mfdataset(
    input_urls,
    chunks={},
    parallel=True,
    coords="minimal",
    data_vars="minimal",
    compat="override",
)


# configure the obstore backed Zarr store for LEAP OSN
osnstore = S3Store(
    "leap-pangeo-pipeline",
    prefix="WW3_GLOB-30M/WW3_GLOB-30M.zarr",
    aws_endpoint="https://nyu1.osn.mghpcc.org",
    access_key_id="",
    secret_access_key="",
    client_options={"allow_http": True},
)
zstore = ObjectStore(osnstore)

# Chunk to 120 timesteps to reach ~100MB chunks

ds.chunk({"time": 120}).to_zarr(
    zstore,
    zarr_format=3,
    consolidated=False,
    mode="w",
)
