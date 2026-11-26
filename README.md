# Overview

For this project, I have built a small, reusable weather-data analysis tool that turns a large CSV into data comparisons, extreme observations, and statistical outliers.

The dataset contains about a million timestamped weather observations for ten major U.S. cities. It includes location, date/time, temperature (°C), humidity (%), precipitation (mm), and wind speed (km/h). The copied data is downloaded from the [Kaggle weather-data dataset](https://www.kaggle.com/datasets/prasad22/weather-data). Its recorded dates run from January 1 through May 18, 2024, so the results describe the first half of 2024 rather than a complete year.

This program uses Pandas to filter, sort, aggregate, and analyze the records. It answers two questions: which location has the highest average temperature, and which location has the highest average humidity? This program also calculates Z-scores and consecutive percentage changes for the selected metric. An optional graph compares average temperature by location. Add `--plot` to save `weather_analysis.png` to see a graph of the average temperatures by location.

[Software Demo Video](http://youtube.link.goes.here)

# Data Analysis Results
 
1. **Which location had the highest average temperature in the available 2024 records?** Los Angeles ranked first, with an average temperature of about 15.08 °C. The averages were calculated by grouping the observations by location and sorting the results from highest to lowest.
2. **Which location had the highest average humidity in the available 2024 records?** Chicago ranked first at about 60.09%. The averages were calculated by grouping the observations by location and sorting from highest to lowest.

The input contains one million observations across ten cities. The limited date coverage should be kept in mind when describing the data as representative of a full year as this showed observations from only January 1 through May 18, 2024.

For the default wind-speed metric, the program found no observations with an absolute Z-score of at least 3. This means there were no large outliers in the findings.

This program also reports the largest percentage change between consecutive readings for wind speed for each location. Very large percentages have resulted because the earlier reading is close to zero, and consecutive readings may not be equally spaced in time.

# Development Environment

- Visual Studio Code
- Python 3 
- Pandas
- Github

# Useful Websites

* [Pandas documentation](https://pandas.pydata.org/docs/)
* [Matplotlib documentation](https://matplotlib.org/stable/)

# Future Work

* Verify the dataset's collection and how observations were sampled for more accurate findings.
* Add comparisons by month and by city for humidity, precipitation, and wind.