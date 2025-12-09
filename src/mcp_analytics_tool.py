"""
Text/Tables/Charts/Forecasting MCP Tool Server

This MCP tool server handles data analysis, visualization, and forecasting operations.
"""

import json
import io
import base64
from typing import Optional
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from prophet import Prophet
import statsmodels.api as sm
from datetime import datetime


class AnalyticsMCPTool:
    """Analytics, visualization, and forecasting operations."""

    @staticmethod
    def query_to_dataframe(data: list[dict]) -> pd.DataFrame:
        """Convert list of dicts to DataFrame."""
        try:
            df = pd.DataFrame(data)
            return df
        except Exception as e:
            raise Exception(f"Failed to create DataFrame: {str(e)}")

    @staticmethod
    def create_table(data: list[dict]) -> str:
        """Convert data to formatted table string."""
        try:
            df = pd.DataFrame(data)
            table_str = df.to_string(index=False)
            return table_str
        except Exception as e:
            return f"Error creating table: {str(e)}"

    @staticmethod
    def create_line_chart(df: pd.DataFrame, x: str, y: str, title: str = "") -> str:
        """Create a line chart and return as base64."""
        try:
            fig = px.line(df, x=x, y=y, title=title)
            return fig.to_json()
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def create_bar_chart(df: pd.DataFrame, x: str, y: str, title: str = "") -> str:
        """Create a bar chart and return as base64."""
        try:
            fig = px.bar(df, x=x, y=y, title=title)
            return fig.to_json()
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def create_pie_chart(df: pd.DataFrame, values: str, names: str, title: str = "") -> str:
        """Create a pie chart and return as base64."""
        try:
            fig = px.pie(df, values=values, names=names, title=title)
            return fig.to_json()
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def create_stacked_bar_chart(df: pd.DataFrame, x: str, y: str, color: str, title: str = "") -> str:
        """Create a stacked bar chart."""
        try:
            fig = px.bar(df, x=x, y=y, color=color, barmode="stack", title=title)
            return fig.to_json()
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def prophet_forecast(df: pd.DataFrame, periods: int = 30, column_name: str = "value") -> str:
        """Run Prophet forecast on data."""
        try:
            # Prepare data for Prophet
            if "ds" not in df.columns:
                # Assume first column is date and second is value
                df_prophet = df.iloc[:, :2].copy()
                df_prophet.columns = ["ds", "y"]
            else:
                df_prophet = df[["ds", column_name]].copy()
                df_prophet.columns = ["ds", "y"]
            
            df_prophet["ds"] = pd.to_datetime(df_prophet["ds"])
            
            # Fit Prophet model
            model = Prophet()
            model.fit(df_prophet)
            
            # Make forecast
            future = model.make_future_dataframe(periods=periods)
            forecast = model.predict(future)
            
            # Return forecast data
            result_df = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(periods)
            return result_df.to_json(orient="records", date_format="iso", default_handler=str)
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def statsmodels_forecast(df: pd.DataFrame, periods: int = 30, method: str = "exponential_smoothing") -> str:
        """Run StatsModels forecast on data."""
        try:
            # Prepare data
            if "ds" not in df.columns:
                df_sm = df.iloc[:, :2].copy()
                df_sm.columns = ["ds", "y"]
            else:
                df_sm = df[["ds", "y"]].copy()
            
            df_sm["ds"] = pd.to_datetime(df_sm["ds"])
            df_sm = df_sm.set_index("ds")
            
            # Choose method
            if method == "exponential_smoothing" and len(df_sm) >= 14:
                model = sm.tsa.ExponentialSmoothing(df_sm["y"], seasonal="add", seasonal_periods=7).fit()
            else:
                model = sm.tsa.Holt(df_sm["y"]).fit()
            
            forecast = model.forecast(steps=periods)
            forecast_df = pd.DataFrame({
                "ds": forecast.index,
                "yhat": forecast.values
            })
            
            return forecast_df.to_json(orient="records", date_format="iso", default_handler=str)
        except Exception as e:
            return json.dumps({"error": str(e)})

    @staticmethod
    def aggregate_by_period(df: pd.DataFrame, date_column: str, value_column: str, period: str = "D") -> str:
        """Aggregate data by time period."""
        try:
            df_copy = df.copy()
            df_copy[date_column] = pd.to_datetime(df_copy[date_column])
            
            agg_df = df_copy.set_index(date_column).resample(period)[value_column].sum().reset_index()
            agg_df.columns = [date_column, "aggregated_value"]
            
            return agg_df.to_json(orient="records", date_format="iso", default_handler=str)
        except Exception as e:
            return json.dumps({"error": str(e)})


# Global tool instance
analytics_tool = AnalyticsMCPTool()


def analytics_create_table(data: str) -> str:
    """Tool function to create table."""
    try:
        data_list = json.loads(data)
        result = analytics_tool.create_table(data_list)
        return result
    except Exception as e:
        return f"Error: {str(e)}"


def analytics_create_line_chart(data: str, x: str, y: str, title: str = "") -> str:
    """Tool function to create line chart."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.create_line_chart(df, x, y, title)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_create_bar_chart(data: str, x: str, y: str, title: str = "") -> str:
    """Tool function to create bar chart."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.create_bar_chart(df, x, y, title)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_create_pie_chart(data: str, values: str, names: str, title: str = "") -> str:
    """Tool function to create pie chart."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.create_pie_chart(df, values, names, title)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_create_stacked_bar(data: str, x: str, y: str, color: str, title: str = "") -> str:
    """Tool function to create stacked bar chart."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.create_stacked_bar_chart(df, x, y, color, title)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_prophet_forecast(data: str, periods: int = 30) -> str:
    """Tool function to run Prophet forecast."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.prophet_forecast(df, periods)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_statsmodels_forecast(data: str, periods: int = 30, method: str = "exponential_smoothing") -> str:
    """Tool function to run StatsModels forecast."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.statsmodels_forecast(df, periods, method)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})


def analytics_aggregate_by_period(data: str, date_column: str, value_column: str, period: str = "D") -> str:
    """Tool function to aggregate by period."""
    try:
        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        result = analytics_tool.aggregate_by_period(df, date_column, value_column, period)
        return result
    except Exception as e:
        return json.dumps({"error": str(e)})
