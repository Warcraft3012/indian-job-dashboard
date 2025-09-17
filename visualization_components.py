import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class Visualizer:
    """
    Reusable Plotly chart components.
    """

    @staticmethod
    def line_trend(df, date_col, value_col, title, color="#138808"):
        df_agg = df.groupby(df[date_col].dt.to_period('M')).size().reset_index(name=value_col)
        df_agg['date'] = df_agg[date_col].dt.to_timestamp()
        fig = px.line(df_agg, x='date', y=value_col, title=title, color_discrete_sequence=[color])
        return fig

    @staticmethod
    def bar_horizontal(series, title, color):
        fig = px.bar(x=series.values, y=series.index, orientation='h', title=title, color_discrete_sequence=[color])
        return fig

    @staticmethod
    def box(df, x, y, title):
        fig = px.box(df, x=x, y=y, title=title)
        return fig

    @staticmethod
    def pie(series, title):
        fig = px.pie(values=series.values, names=series.index, title=title)
        return fig
