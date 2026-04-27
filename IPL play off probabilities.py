import pandas as pd
import random
import matplotlib.pyplot as plt
from collections import defaultdict

# Load data
points_df = pd.read_excel(r"E:\cricket\IPL playoffs chances\IPLMatches.xlsx", sheet_name='PointsTable')
matches_df = pd.read_excel(r"E:\cricket\IPL playoffs chances\IPLMatches.xlsx", sheet_name='RemainingMatches')

# Convert to dictionary
points = dict(zip(points_df['Team'], points_df['Points']))
nrr = dict(zip(points_df['Team'], points_df['NRR']))
teams = list(points.keys())
remaining_matches = list(zip(matches_df['Team1'], matches_df['Team2']))

# Simulation
simulations = 10000
qualify_count = defaultdict(int)

for _ in range(simulations):
    sim_points = points.copy()
    sim_nrr = nrr.copy()

    for team1, team2 in remaining_matches:
        winner = random.choice([team1, team2])
        sim_points[winner] += 2

        # Simulate small NRR improvement for winner
        sim_nrr[winner] += random.uniform(0.01, 0.05)
        sim_nrr[team1 if winner == team2 else team2] -= random.uniform(0.01, 0.05)

    # Sort by points, then NRR
    sorted_teams = sorted(sim_points.items(), key=lambda x: (-x[1], -sim_nrr[x[0]]))
    top4 = [team for team, _ in sorted_teams[:4]]

    for team in top4:
        qualify_count[team] += 1

# Final probabilities
probabilities = {team: qualify_count[team] / simulations for team in teams}
results_df = pd.DataFrame({
    'Team': teams,
    'Playoff_Probability (%)': [round(probabilities[team] * 100, 2) for team in teams]
}).sort_values(by='Playoff_Probability (%)', ascending=False)

# Save to Excel
results_df.to_excel('E:\cricket\IPL playoffs chances\Playoff_probabilities.xlsx', index=False)

# Team abbreviation mapping
team_abbr = {
    'Punjab Kings': 'PBKS',
    'Rajasthan Royals': 'RR',
    'Royal Challengers Bengaluru': 'RCB',
    'Sunrisers Hyderabad': 'SRH',
    'Delhi Capitals': 'DC',
    'Chennai Super Kings': 'CSK',
    'Gujarat Titans': 'GT',
    'Mumbai Indians': 'MI',
    'Kolkata Knight Riders': 'KKR',
    'Lucknow Super Giants': 'LSG'
}

# Map full team names to abbreviations for plotting
results_df['Abbr'] = results_df['Team'].map(team_abbr)

# Plot bar chart with abbreviations
plt.figure(figsize=(10, 6))
bars = plt.bar(results_df['Abbr'], results_df['Playoff_Probability (%)'], color='skyblue')
plt.title('IPL Playoff Qualification Probability')
plt.ylabel('Probability (%)')
plt.ylim(0, 100)
plt.xticks(rotation=45)
plt.tight_layout()

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2, height + 1,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=9)

# Add author credit below the chart
plt.figtext(0.99, 0.01, 'By SRI Harsha Bollisetti', ha='right', va='bottom', fontsize=10, color='gray')

plt.savefig('ipl_Top2_probabilities_chart.png')
plt.show()

print("✅ Results saved to Excel and playoff chart saved as 'ipl_playoff_probabilities_chart.png'")


