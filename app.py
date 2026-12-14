"""
NYC Uber Pickup Guide

Purpose: Analyze historical Uber pickup patterns in New York
City during April 2014.

Intended user: Uber drivers interested in exploring historical
pickup times, daily trends, and pickup locations.

Dataset: uber_nyc_pickups_april2014_sample.csv

AI tools used: OpenAI's ChatGPT for code generation and optimization, and debugging assistance.
"""
# #[DEPLOY]
# Link: ... your actual Streamlit Community Cloud link
#
# ... how you handled files, dependencies, or another deployment issue
# Run with: streamlit run app.py
# NYC Uber Pickup Guide
# Analyzes historical Uber pickup patterns from April 2014

import os
import pandas as pd
import streamlit as st

#get data with uber pickups and store as pandas dataframe
file_path = os.path.join(os.path.dirname(__file__), 'uber_nyc_pickups_april2014_sample.csv')
uber_data = pd.read_csv(file_path)

#check the number of rows and columns
print("Dataset dimensions:", uber_data.shape)

#check column names
print("Column names:", uber_data.columns)

#check data types
print("Data types:", uber_data.dtypes)

#check for missing values in each column
print("Missing values:", uber_data.isnull().sum())

#check for completely identical rows
print("Duplicate rows:", uber_data.duplicated().sum())

#check whether any individual field uniquely identifies a pickup
print("Date/Time is unique:", uber_data["Date/Time"].is_unique)
print("Latitude is unique:", uber_data["Lat"].is_unique)
print("Longitude is unique:", uber_data["Lon"].is_unique)
print("Base is unique:", uber_data["Base"].is_unique)

#change date and time column to datetime format
uber_data['Date/Time'] = pd.to_datetime(uber_data['Date/Time'])

#date range
print("Earliest pickup:", uber_data["Date/Time"].min())
print("Latest pickup:", uber_data["Date/Time"].max())

#make columns for hour and day an date
uber_data['hour'] = uber_data['Date/Time'].dt.hour
uber_data['day'] = uber_data['Date/Time'].dt.day_name()
uber_data["date"] = uber_data["Date/Time"].dt.date


# #[REUSE_FUNC]
def create_pickup_table(data, column, full_range, fill_value=0):

    # Count the number of pickups for each hour or date
    table = data.pivot_table(index=column, values="Date/Time", aggfunc="count")

    # Fill in missing hours or dates with zero
    complete_table = table.reindex(full_range, fill_value=fill_value)

    # Return the final table
    return complete_table

#title and description for the Streamlit app
st.title("NYC Uber Pickup Guide")
st.write("Search through New York Uber pickup patterns in April of 2014.")

#question1
#user picks the day
st.header("Select a day of the week to see Uber pickup patterns")
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
selected_day = st.selectbox("Select a day of the week", days)

#filter data 
matching_day = uber_data["day"] == selected_day
filtered_data = uber_data[matching_day]

#count pickups by the hour using the function
hours = list(range(24))
pickup_count = create_pickup_table(filtered_data, "hour", hours)

#show total number of pick ups
st.write("Total pickups: " + str(len(filtered_data)))

# #[MANUAL_CALC]
#find the percentage of pickups on the selected day
total_pickups = len(uber_data)
day_pickups = len(filtered_data)

percentage = (day_pickups / total_pickups) * 100
percentage = round(percentage, 2)

st.write("Percentage of all pickups on " + selected_day + ": " + str(percentage) + "%")

# #[LOOP_VS_PANDAS]
#find the busiest hour using a loop
highest = 0
busiest_hour = 0

for hour in pickup_count.index:
    count = pickup_count.loc[hour, "Date/Time"]
    if count > highest:
        highest = count
        busiest_hour = hour

#find the busiest hour using pandas
highest_pandas = pickup_count["Date/Time"].max()
busiest_pandas = pickup_count["Date/Time"].idxmax()

#check if both results are the same
print("Pickup counts match:", highest == highest_pandas)
print("Busiest hours match:", busiest_hour == busiest_pandas)

#show the busiest hour and number of pickups
st.write("Busiest hour: " + str(busiest_hour) + ":00")
st.write("Highest hourly pickup count: " + str(highest))

#verify that the hourly counts match the filtered data
print("All 24 hours included:", len(pickup_count) == 24)
print("Pickup totals match:", pickup_count["Date/Time"].sum() == len(filtered_data))

#create bar chart
st.subheader("Uber pickups by hour on " + selected_day)
st.bar_chart(pickup_count, x_label="Hour of the Day", y_label="Number of Pickups", color="#620080")
#question2
st.header("Daily Uber Pickup Trends")
st.write("Select a date range to compare daily Uber pickup volume.")

#find the range of dates
first_date = uber_data["date"].min()
last_date = uber_data["date"].max()

#user selects the starting and ending dates
start_date = st.date_input("Select a starting date", value=first_date, min_value=first_date, max_value=last_date)
end_date = st.date_input("Select an ending date", value=last_date, min_value=first_date, max_value=last_date)

#check that the selected date range is correct
if start_date > end_date:
    st.error("The starting date must be before or equal to the ending date.")

else:
    #[AI_REWRITE]
    #matching_dates = (uber_data["date"] >= start_date) & (uber_data["date"] <= end_date)
    #daily_data = uber_data[matching_dates]

    #filter pickups within range
    daily_data = uber_data[(uber_data["date"] >= start_date) & (uber_data["date"] <= end_date)]
    

    #count pickups by date using the function
    dates = pd.date_range(start_date, end_date).date
    daily_count = create_pickup_table(daily_data, "date", dates, fill_value=0)

    #check that the daily counts match the filtered data
    print("Daily pickup totals match:", daily_count["Date/Time"].sum() == len(daily_data))

    #create line chart
    st.subheader("Uber Pickups by Date")
    st.line_chart(daily_count, x_label="Date", y_label="Number of Pickups", color="#008066")

    #show total pickups within the selected date range
    st.write("Total pickups in selected date range: " + str(len(daily_data)))

    #notify the user if there are no recorded pickups
    if daily_data.empty:
        st.info("No pickups were recorded in the selected date range.")

#question3
st.header("Uber Pickup Locations")
st.write("Select a range of hours to explore where Uber pickups occurred.")

start_hour, end_hour = st.slider("Select pickup hours (24-hour format)", 0, 23, (8, 17))

# #[AI_REWRITE]
#matching_hours = (uber_data["hour"] >= start_hour) & (uber_data["hour"] <= end_hour)
#map_data = uber_data[matching_hours]

#filter pickups starting at the selected hour
map_data = uber_data[uber_data["hour"] >= start_hour]

#filter pickups up to the ending hour
map_data = map_data[map_data["hour"] <= end_hour]

#remove records with missing coordinates
map_data = map_data.dropna(subset=["Lat", "Lon"])

#check if there are pickups to display
if map_data.empty:
    st.info("No pickup locations are available for the selected hours.")

else:
    #display pickup locations on the map
    st.subheader("Uber Pickup Locations by Selected Hours")
    st.map(map_data, latitude="Lat", longitude="Lon", color="#D9EC71", size=30)

    #show total number of mapped pickups
    st.write("Total mapped pickups: " + str(len(map_data)))

    st.caption("Each dot represents a recorded pickup. Areas with more dots indicate a greater concentration of recorded pickups.")
