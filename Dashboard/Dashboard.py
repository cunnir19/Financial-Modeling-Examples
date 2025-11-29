import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html

# === Step 1: Load Excel File ===
# Replace 'your_file.xlsx' with your file path
excel_file_path = 'your_file.xlsx'  # <-- EDIT THIS
df = pd.read_excel(excel_file_path, engine='openpyxl')

# === Step 2: Group and Sum Values by Nominator Country ===
country_values = df.groupby('Nominator Country')['Value'].sum().reset_index()
country_values.columns = ['Country', 'Total Value']

# === Step 3: Create Choropleth Map ===
fig = px.choropleth(
    country_values,
    locations="Country",
    locationmode="country names",
    color="Total Value",
    hover_name="Country",
    color_continuous_scale=px.colors.sequential.Plasma,
    title="Total Value by Nominator Country"
)

# === Step 4: Build Dash App ===
app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Nominator Country Dashboard", style={'textAlign': 'center'}),
    dcc.Graph(figure=fig)
])

# === Step 5: Run Server ===
if __name__ == '__main__':
    app.run_server(debug=True)
