# NYC Airbnb Listings Dashboard

## Install
    pip install -r requirements.txt

## Run
    streamlit run app.py

## Dataset
- Source: https://www.kaggle.com/datasets/arianazmoudeh/airbnbopendata
- File: `data/Airbnb_Open_Data.csv`
- License: Open Database License (contents © original authors), as listed on Kaggle
- Based on Inside Airbnb data; the uploader added columns and inconsistencies for cleaning practice.

## Cleaning steps
- Removed duplicate rows and standardised column names.
- Converted `price` and `service_fee` from text to numbers.
- Fixed borough typos (`brookln`, `manhatan`).
- Set impossible minimum nights, availability and future review dates to missing.
- Dropped mostly empty and constant columns.
- Filled numeric gaps with the median and text gaps with "Unknown".

## Limitations
`last review` is the date of a listing's latest review, not a booking date.

## Main insights
1. (apne charts dekh kar likhein)
2.
3.
