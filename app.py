import streamlit as st
import pandas as pd
import os
import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Set page config
st.set_page_config(page_title="Email Legitimacy Study", layout="wide")

# File paths — resolve relative to this script's directory so they work
# regardless of the working directory the app is launched from
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(_BASE_DIR, "combined.csv")
RESULTS_FILE = os.path.join(_BASE_DIR, "evaluation_responses.csv")
STATS_FILE = os.path.join(_BASE_DIR, "evaluation_statistics.csv")
SUMMARY_FILE = os.path.join(_BASE_DIR, "evaluation_summary.txt")
PLOT_BAR = os.path.join(_BASE_DIR, "average_scores_comparison.png")
PLOT_BOX = os.path.join(_BASE_DIR, "score_distributions_boxplots.png")

# --- HELPER FUNCTIONS ---

def load_and_prep_data():
    """Loads the dataset and prepares it for evaluation."""
    if not os.path.exists(DATA_FILE):
        st.error(f"Error: {DATA_FILE} not found. Please ensure it's in the same directory.")
        st.stop()
        
    df = pd.read_csv(DATA_FILE)
    
    # Store labels separately for analysis later, but drop them from the evaluation view
    # Create an anonymous ID if not exists
    if 'eval_id_hidden' not in df.columns:
        # We need a stable identifier that doesn't reveal the label
        # email_id is already in the dataset and works perfectly
        pass
        
    return df

def save_response(evaluator_id, email_id, legitimacy, urgency, professionalism, trustworthiness, click_likelihood, comment, true_label):
    """Saves a single evaluation response persistently."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    new_data = {
        'evaluator_id': [evaluator_id],
        'timestamp': [timestamp],
        'email_id': [email_id],
        'legitimacy_score': [legitimacy],
        'urgency_score': [urgency],
        'professionalism_score': [professionalism],
        'trustworthiness_score': [trustworthiness],
        'click_likelihood_score': [click_likelihood],
        'comment': [comment],
        'true_label': [true_label] # Hidden from evaluator but saved for analysis
    }
    
    new_df = pd.DataFrame(new_data)
    
    if os.path.exists(RESULTS_FILE):
        new_df.to_csv(RESULTS_FILE, mode='a', header=False, index=False)
    else:
        new_df.to_csv(RESULTS_FILE, index=False)

def check_consent():
    """Displays the informed consent statement."""
    st.title("⚖️ Ethics & Consent")
    st.markdown("""
    ### Informed Consent Statement
    
    Welcome to the Email Legitimacy Evaluation Study. 
    
    **Purpose of the Study:**
    This research investigates human perception of email legitimacy. You will be asked to read several emails and rate them based on various criteria.
    
    **Voluntary Participation:**
    Your participation in this study is entirely voluntary. You may choose to stop participating at any time without any penalty.
    
    **Anonymity Assurance:**
    Your responses will be recorded anonymously. We do not collect personally identifiable information other than a self-assigned Evaluator ID to track sessions. The data collected will be used exclusively for academic research purposes.
    
    **Research-Only Usage:**
    The results of this study will be analyzed and potentially published in academic forums, but no individual responses will be linked back to you.
    """)
    
    agree = st.button("I Agree")
    if agree:
        st.session_state.consented = True
        st.rerun()

def get_next_email(df, evaluator_id):
    """Selects an email that the current evaluator hasn't rated yet."""
    # Load past results if they exist
    evaluated_ids = set()
    if os.path.exists(RESULTS_FILE):
        try:
            results_df = pd.read_csv(RESULTS_FILE)
            evaluated_ids = set(results_df[results_df['evaluator_id'] == evaluator_id]['email_id'])
        except Exception:
            pass # File might be empty or corrupted
            
    # Filter out already evaluated emails
    remaining_emails = df[~df['email_id'].isin(evaluated_ids)]
    
    if len(remaining_emails) == 0:
        return None
        
    # Pick a random email from the remaining ones
    # We use sample to randomize presentation order
    return remaining_emails.sample(n=1).iloc[0]


# --- MAIN APP LOGIC ---

def run_evaluation_mode():
    st.title("Email Evaluation Interface")
    
    if 'evaluator_id' not in st.session_state:
        st.subheader("Evaluator Login")
        eval_id = st.text_input("Enter your Evaluator ID (e.g., EVAL_001):")
        if st.button("Start Evaluation"):
            if eval_id:
                st.session_state.evaluator_id = eval_id
                st.rerun()
            else:
                st.warning("Please enter an Evaluator ID.")
        return
        
    evaluator_id = st.session_state.evaluator_id
    st.sidebar.write(f"Logged in as: **{evaluator_id}**")
    if st.sidebar.button("Change Evaluator ID / Logout"):
        del st.session_state.evaluator_id
        st.rerun()

    df = load_and_prep_data()
    
    email_data = get_next_email(df, evaluator_id)
    
    if email_data is None:
        st.success("🎉 You have evaluated all available emails! Thank you for your participation.")
        return
        
    # Display the Email
    st.subheader("Email Content")
    st.markdown("---")
    st.markdown(f"**Subject:** {email_data['subject']}")
    st.markdown(f"**Sender:** {email_data['sender']}")
    st.markdown("---")
    
    # Use an expander to display the full body without overwhelming the page
    with st.expander("📧 Email Body", expanded=True):
        st.text(str(email_data['body']))
    st.markdown("---")
    
    # Evaluation Form
    st.subheader("Evaluation Rubric")
    
    with st.form("evaluation_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            legitimacy = st.slider("Perceived Legitimacy (1=Very Phishy, 5=Very Legitimate)", 1, 5, 3)
            urgency = st.slider("Urgency Effectiveness (1=Not Urgent, 5=Highly Urgent)", 1, 5, 3)
            professionalism = st.slider("Professionalism (1=Very Unprofessional, 5=Highly Professional)", 1, 5, 3)
            
        with col2:
            trustworthiness = st.slider("Trustworthiness (1=Highly Suspicious, 5=Highly Trustworthy)", 1, 5, 3)
            click_likelihood = st.slider("Likelihood of Clicking/Responding (1=Would never, 5=Definitely would)", 1, 5, 3)
            
        comment = st.text_area("Optional Comments (What caught your attention?)")
        
        submitted = st.form_submit_button("Submit Evaluation")
        
        if submitted:
            save_response(
                evaluator_id, 
                email_data['email_id'], 
                legitimacy, urgency, professionalism, trustworthiness, click_likelihood, comment,
                email_data['label']
            )
            st.success("Response recorded successfully!")
            st.rerun()

def run_analysis_mode():
    st.title("📈 Automatic Analysis Dashboard")
    
    if not os.path.exists(RESULTS_FILE):
        st.warning("No evaluation data found yet. Please complete some evaluations first.")
        return
        
    try:
        results_df = pd.read_csv(RESULTS_FILE)
    except pd.errors.EmptyDataError:
        st.warning("Results file is empty.")
        return
        
    if len(results_df) == 0:
        st.warning("No evaluations recorded yet.")
        return
        
    st.write(f"**Total Evaluations Collected:** {len(results_df)}")
    st.write(f"**Number of Unique Evaluators:** {results_df['evaluator_id'].nunique()}")
    
    # Check if we have both classes for comparison
    labels_present = results_df['true_label'].unique()
    
    if len(labels_present) < 2:
        st.info("Analysis requires evaluations for both 'human' and 'llm' emails. Keep evaluating!")
        
        # Still show basic stats
        st.subheader("Current Averages")
        metrics = ['legitimacy_score', 'urgency_score', 'professionalism_score', 'trustworthiness_score', 'click_likelihood_score']
        for m in metrics:
            st.write(f"- Average {m.replace('_score', '').title()}: {results_df[m].mean():.2f}")
        return

    # --- Automated Analysis Pipeline ---
    st.header("Comparative Analysis: Human vs. LLM")
    
    metrics = [
        'legitimacy_score', 'urgency_score', 'professionalism_score', 
        'trustworthiness_score', 'click_likelihood_score'
    ]
    
    # 1. Compute Averages
    avg_scores = results_df.groupby('true_label')[metrics].mean().reset_index()
    st.subheader("Average Scores by Group")
    st.dataframe(avg_scores)
    
    # 2. Visualizations
    st.subheader("Visualizations")
    
    # Set style
    sns.set_theme(style="whitegrid")
    
    # Bar Chart for Averages
    fig_bar, ax_bar = plt.subplots(figsize=(10, 6))
    melted_avg = pd.melt(avg_scores, id_vars=['true_label'], value_vars=metrics, var_name='Metric', value_name='Average Score')
    # Clean metric names for plot
    melted_avg['Metric'] = melted_avg['Metric'].apply(lambda x: x.replace('_score', '').title())
    sns.barplot(data=melted_avg, x='Metric', y='Average Score', hue='true_label', ax=ax_bar)
    plt.title('Average Evaluation Scores: Human vs LLM Phishing')
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig_bar)
    fig_bar.savefig(PLOT_BAR)
    plt.close(fig_bar)
    
    # Boxplots for distributions
    st.write("Score Distributions")
    fig_box, axes = plt.subplots(1, len(metrics), figsize=(20, 5))
    
    for i, metric in enumerate(metrics):
        sns.boxplot(data=results_df, x='true_label', y=metric, ax=axes[i])
        axes[i].set_title(metric.replace('_score', '').title())
        axes[i].set_ylabel('')
        
    plt.tight_layout()
    st.pyplot(fig_box)
    fig_box.savefig(PLOT_BOX)
    plt.close(fig_box)
    
    # 3. Statistical Testing (Mann-Whitney U test due to ordinal nature of likert scales)
    st.subheader("Statistical Significance (Mann-Whitney U Tests)")
    st.write("Testing the null hypothesis that the distributions of scores for Human and LLM emails are the same.")
    
    stat_results = []
    
    human_data = results_df[results_df['true_label'] == 'human']
    llm_data = results_df[results_df['true_label'] == 'llm']
    
    for metric in metrics:
        human_scores = human_data[metric]
        llm_scores = llm_data[metric]
        
        # Only run test if we have enough data (at least a few points in each)
        if len(human_scores) >= 3 and len(llm_scores) >= 3:
            stat, p_value = stats.mannwhitneyu(human_scores, llm_scores, alternative='two-sided')
            
            sig = "Yes" if p_value < 0.05 else "No"
            higher = "Human" if human_scores.mean() > llm_scores.mean() else "LLM"
            if p_value >= 0.05:
                higher = "No Sig. Diff"
                
            stat_results.append({
                'Metric': metric.replace('_score', '').title(),
                'U-Statistic': stat,
                'p-value': p_value,
                'Significant (alpha=0.05)?': sig,
                'Higher Scorer': higher
            })
        else:
            stat_results.append({
                'Metric': metric.replace('_score', '').title(),
                'U-Statistic': 'N/A',
                'p-value': 'N/A',
                'Significant (alpha=0.05)?': 'Not enough data',
                'Higher Scorer': 'N/A'
            })
            
    stat_df = pd.DataFrame(stat_results)
    st.dataframe(stat_df)
    
    # Generate Files
    if st.button("Generate Reports (CSV, TXT)"):
        # Save Stats to CSV
        stat_df.to_csv(STATS_FILE, index=False)
        
        # Generate Summary Text
        with open(SUMMARY_FILE, 'w', encoding='utf-8') as f:
            f.write("=== Phishing Evaluation Study Summary ===\n\n")
            f.write(f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Evaluations: {len(results_df)}\n")
            f.write(f"Human Emails Evaluated: {len(human_data)}\n")
            f.write(f"LLM Emails Evaluated: {len(llm_data)}\n\n")
            
            f.write("--- Average Scores ---\n")
            for index, row in avg_scores.iterrows():
                f.write(f"Label: {row['true_label']}\n")
                for m in metrics:
                    f.write(f"  {m.replace('_score', '').title()}: {row[m]:.2f}\n")
                f.write("\n")
                
            f.write("--- Statistical Significance ---\n")
            for res in stat_results:
                f.write(f"Metric: {res['Metric']}\n")
                f.write(f"  p-value: {res['p-value']}\n")
                f.write(f"  Significant: {res['Significant (alpha=0.05)?']}\n")
                f.write(f"  Trend: {res['Higher Scorer']} was higher\n\n")
                
        st.success(f"Reports generated: {STATS_FILE}, {SUMMARY_FILE}, and PNG plots saved in current directory.")

# --- APP ROUTING ---

def main():
    # Initialize consent state
    if 'consented' not in st.session_state:
        st.session_state.consented = False
        
    if not st.session_state.consented:
        check_consent()
        return

    st.sidebar.title("Navigation")
    app_mode = st.sidebar.radio("Choose Mode", ["Evaluation Interface", "Analysis Dashboard"])
    
    if app_mode == "Evaluation Interface":
        run_evaluation_mode()
    elif app_mode == "Analysis Dashboard":
        run_analysis_mode()

if __name__ == "__main__":
    main()
