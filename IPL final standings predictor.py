import pandas as pd
import random
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

# ============================================
# IPL Final Points Table Standings Predictor
# ============================================

# Load data
points_df = pd.read_excel(r"E:\cricket\IPL playoffs chances\IPLMatches.xlsx", sheet_name='PointsTable')
matches_df = pd.read_excel(r"E:\cricket\IPL playoffs chances\IPLMatches.xlsx", sheet_name='RemainingMatches')

# Convert to dictionary
points = dict(zip(points_df['Team'], points_df['Points']))
nrr = dict(zip(points_df['Team'], points_df['NRR']))
teams = list(points.keys())
remaining_matches = list(zip(matches_df['Team1'], matches_df['Team2']))

print(f"Current Points Table:\n{points_df[['Team', 'Points', 'NRR']].to_string(index=False)}\n")
print(f"Remaining Matches: {len(remaining_matches)}")
for m in remaining_matches:
    print(f"  {m[0]} vs {m[1]}")
print()

# Simulation
simulations = 10000
all_standings = []

for _ in range(simulations):
    sim_points = points.copy()
    sim_nrr = nrr.copy()

    for team1, team2 in remaining_matches:
        winner = random.choice([team1, team2])
        sim_points[winner] += 2

        # Simulate NRR improvement for winner
        sim_nrr[winner] += random.uniform(0.01, 0.05)
        sim_nrr[team1 if winner == team2 else team2] -= random.uniform(0.01, 0.05)

    # Sort by points, then NRR
    sorted_teams = sorted(sim_points.items(), key=lambda x: (-x[1], -sim_nrr[x[0]]))
    all_standings.append([team for team, _ in sorted_teams])

# Analyze final positions for each team
position_counts = {team: defaultdict(int) for team in teams}

for standing in all_standings:
    for pos, team in enumerate(standing, 1):
        position_counts[team][pos] += 1

# Calculate expected position and probability ranges
final_standings = []
for team in teams:
    positions = position_counts[team]
    total = sum(positions.values())
    
    # Expected position (weighted average)
    expected_pos = sum(pos * count for pos, count in positions.items()) / total
    
    # Find most likely position
    most_likely_pos = max(positions, key=positions.get)
    
    # Find position range (90% confidence)
    cumsum = 0
    lower_pos, upper_pos = 1, 10
    for pos in range(1, 11):
        cumsum += positions[pos]
        if cumsum >= total * 0.05 and lower_pos == 10:
            lower_pos = pos
        if cumsum >= total * 0.95:
            upper_pos = pos
            break
    
    final_standings.append({
        'Team': team,
        'Expected_Position': round(expected_pos, 1),
        'Most_Likely_Position': most_likely_pos,
        'Position_Range': f"{lower_pos}-{upper_pos}",
        'Points': points[team],
        'NRR': nrr[team]
    })

# Create results DataFrame
results_df = pd.DataFrame(final_standings)
results_df = results_df.sort_values(by='Expected_Position')

# Add position labels
results_df['Predicted_Final_Standing'] = range(1, len(results_df) + 1)

# Team abbreviation mapping (moved up before use)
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

# ============================================
# Create position probability matrix
# ============================================
position_prob_matrix = pd.DataFrame(0.0, index=teams, columns=[f'Pos{i}' for i in range(1, 11)])

for team in teams:
    positions = position_counts[team]
    total = sum(positions.values())
    for pos, count in positions.items():
        position_prob_matrix.loc[team, f'Pos{pos}'] = round(count / total * 100, 1)

# Rename columns for display
position_prob_matrix.columns = [f'{i}' for i in range(1, 11)]

# Add abbreviation column
position_prob_matrix['Abbr'] = position_prob_matrix.index.map(team_abbr)

# Reorder columns
position_prob_matrix = position_prob_matrix[['Abbr'] + [str(i) for i in range(1, 11)]]

# Display results
print("=" * 100)
print("PREDICTED FINAL POINTS TABLE STANDINGS - POSITION PROBABILITY MATRIX (%)")
print("=" * 100)
print(position_prob_matrix.to_string())
print()

# Save to Excel with multiple sheets
with pd.ExcelWriter('E:\\cricket\\IPL playoffs chances\\Final_standings_prediction.xlsx') as writer:
    # Summary sheet
    summary_df = results_df[['Predicted_Final_Standing', 'Team', 'Expected_Position', 
                             'Position_Range', 'Points', 'NRR']].copy()
    summary_df.columns = ['Position', 'Team', 'Expected Pos', 'Likely Range', 'Current Points', 'Current NRR']
    # Convert Points to integer
    summary_df['Current Points'] = summary_df['Current Points'].astype(int)
    summary_df['Current NRR'] = summary_df['Current NRR'].round(3)
    # Round Expected Pos to nearest integer
    summary_df['Expected Pos'] = summary_df['Expected Pos'].round().astype(int)
    summary_df.to_excel(writer, sheet_name='Summary', index=False)
    
    # Position probability matrix sheet
    position_prob_matrix.reset_index().rename(columns={'index': 'Team'}).to_excel(writer, sheet_name='Position_Probabilities', index=False)

# Map abbreviations
results_df['Abbr'] = results_df['Team'].map(team_abbr)

# ============================================
# Plot heatmap for position probabilities (column-specific gradient)
# ============================================
fig, ax = plt.subplots(figsize=(14, 8))

# Prepare data for heatmap (only numeric columns)
heatmap_data = position_prob_matrix[[str(i) for i in range(1, 11)]].values

# Create custom colormap with column-specific normalization
from matplotlib import cm
from matplotlib.colors import Normalize

# Get lighter Blues colormap (adjust for lighter colors)
cmap = plt.get_cmap('Blues', 8)  # Use fewer colors for lighter gradient

# Plot each column with its own normalization
for j in range(10):
    col_data = heatmap_data[:, j]
    col_norm = Normalize(vmin=min(col_data), vmax=max(col_data))
    col_data_normalized = col_norm(col_data)
    for i in range(len(teams)):
        # Use lighter colors by adjusting alpha
        base_color = cmap(col_data_normalized[i])
        # Make it lighter by blending with white
        from matplotlib.colors import to_rgb, to_rgba
        lighter_color = tuple(min(1, c + 0.4) for c in to_rgb(base_color))
        ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, facecolor=lighter_color, edgecolor='white', linewidth=0.5))

ax.set_xlim(-0.5, 9.5)
ax.set_ylim(-0.5, len(teams)-0.5)

# Set ticks
ax.set_xticks(range(10))
ax.set_xticklabels([str(i) for i in range(1, 11)])
ax.set_yticks(range(len(teams)))
ax.set_yticklabels([team_abbr.get(t, t) for t in position_prob_matrix.index])

ax.set_xlabel('Final Position', fontsize=12)
ax.set_ylabel('Team', fontsize=12)
ax.set_title('IPL Position Probability Matrix (%)', fontsize=14)

# Add text annotations in each cell
for i in range(len(teams)):
    for j in range(10):
        value = heatmap_data[i, j]
        text_color = 'black'  # Always use black for better visibility on light colors
        ax.text(j, i, f'{value:.1f}', ha='center', va='center', 
                fontsize=8, color=text_color, fontweight='bold')

# Set ticks
ax.set_xticks(range(10))
ax.set_xticklabels([str(i) for i in range(1, 11)])
ax.set_yticks(range(len(teams)))
ax.set_yticklabels([team_abbr.get(t, t) for t in position_prob_matrix.index])

ax.set_xlabel('Final Position', fontsize=12)
ax.set_ylabel('Team', fontsize=12)
ax.set_title('IPL Position Probability Matrix (%)', fontsize=14)

plt.tight_layout()

# Add author credit
plt.figtext(0.99, 0.01, 'By SRI Harsha Bollisetti', ha='right', va='bottom', fontsize=10, color='gray')

plt.savefig('ipl_final_standings_prediction.png', dpi=150, bbox_inches='tight')
plt.show()

print("✅ Final standings prediction saved to Excel and chart saved as 'ipl_final_standings_prediction.png'")