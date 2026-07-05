import streamlit as st
import sqlite3
import pandas as pd
from database import get_analytics_summary, get_popular_colleges

# Admin page configuration
st.set_page_config(
    page_title="Admin Panel - Admission Predictor",
    page_icon="🔐",
    layout="wide"
)

# Simple password protection
def check_password():
    """Returns True if the user entered correct password"""
    def password_entered():
        if st.session_state["password"] == "admin123":  # Change this password
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False
    
    if "password_correct" not in st.session_state:
        st.text_input("Enter Admin Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Enter Admin Password", type="password", on_change=password_entered, key="password")
        st.error("❌ Incorrect password")
        return False
    else:
        return True

if not check_password():
    st.stop()

st.title("🔐 Admin Panel - Admission Predictor")

# Get database connection
def get_db_connection():
    return sqlite3.connect('admission_predictor.db')

# Tabs for different data views
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview", "👥 Users", "🔍 Searches", "📈 Predictions", "💬 Chats", "📋 Leads"
])

# Tab 1: Overview
with tab1:
    st.header("System Overview")
    
    stats = get_analytics_summary()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Users", stats['total_users'])
    with col2:
        st.metric("Total Searches", stats['total_searches'])
    with col3:
        st.metric("Total Predictions", stats['total_predictions'])
    with col4:
        st.metric("Avg Probability", f"{stats['avg_probability']}%")
    with col5:
        st.metric("Total Leads", stats['total_leads'])
    
    st.markdown("---")
    st.subheader("Popular Colleges")
    popular = get_popular_colleges(10)
    if popular:
        popular_df = pd.DataFrame(popular, columns=['College', 'District', 'Search Count'])
        st.dataframe(popular_df, use_container_width=True)

# Tab 2: Users
with tab2:
    st.header("Registered Users")
    
    conn = get_db_connection()
    users_df = pd.read_sql_query('''
        SELECT user_id, email, phone, district, 
               datetime(created_at, 'localtime') as created_at
        FROM users 
        ORDER BY created_at DESC
    ''', conn)
    conn.close()
    
    if not users_df.empty:
        st.dataframe(users_df, use_container_width=True)
        
        # Download button
        csv = users_df.to_csv(index=False)
        st.download_button("📥 Download Users Data", csv, "users.csv", "text/csv")
        
        # User statistics
        st.subheader("Users by District")
        district_counts = users_df['district'].value_counts()
        st.bar_chart(district_counts)
    else:
        st.info("No users registered yet")

# Tab 3: Searches
with tab3:
    st.header("College Searches")
    
    conn = get_db_connection()
    searches_df = pd.read_sql_query('''
        SELECT s.search_id, u.email, s.stream, s.district, 
               s.min_cutoff, s.max_fee, s.min_placement, 
               s.course_name, s.results_count,
               datetime(s.search_date, 'localtime') as search_date
        FROM college_searches s
        LEFT JOIN users u ON s.user_id = u.user_id
        ORDER BY s.search_date DESC
    ''', conn)
    conn.close()
    
    if not searches_df.empty:
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            filter_stream = st.multiselect("Filter by Stream", searches_df['stream'].unique())
        with col2:
            filter_district = st.multiselect("Filter by District", searches_df['district'].unique())
        
        filtered_df = searches_df
        if filter_stream:
            filtered_df = filtered_df[filtered_df['stream'].isin(filter_stream)]
        if filter_district:
            filtered_df = filtered_df[filtered_df['district'].isin(filter_district)]
        
        st.dataframe(filtered_df, use_container_width=True)
        
        csv = filtered_df.to_csv(index=False)
        st.download_button("📥 Download Searches Data", csv, "searches.csv", "text/csv")
        
        # Analytics
        st.subheader("Search Trends")
        searches_by_date = searches_df.groupby(searches_df['search_date'].str[:10]).size()
        st.line_chart(searches_by_date)
    else:
        st.info("No searches recorded yet")

# Tab 4: Predictions
with tab4:
    st.header("Admission Predictions")
    
    conn = get_db_connection()
    predictions_df = pd.read_sql_query('''
        SELECT p.prediction_id, u.email, p.college_name, p.college_district,
               p.course, p.student_12th, p.student_10th, p.student_district,
               p.entrance_score, p.predicted_probability, 
               CASE WHEN p.quota_applicable THEN 'Yes' ELSE 'No' END as quota_applicable,
               datetime(p.prediction_date, 'localtime') as prediction_date
        FROM admission_predictions p
        LEFT JOIN users u ON p.user_id = u.user_id
        ORDER BY p.prediction_date DESC
    ''', conn)
    conn.close()
    
    if not predictions_df.empty:
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_college = st.multiselect("Filter by College", predictions_df['college_name'].unique())
        with col2:
            filter_course = st.multiselect("Filter by Course", predictions_df['course'].unique())
        with col3:
            prob_range = st.slider("Probability Range", 0, 100, (0, 100))
        
        filtered_df = predictions_df
        if filter_college:
            filtered_df = filtered_df[filtered_df['college_name'].isin(filter_college)]
        if filter_course:
            filtered_df = filtered_df[filtered_df['course'].isin(filter_course)]
        filtered_df = filtered_df[
            (filtered_df['predicted_probability'] >= prob_range[0]) & 
            (filtered_df['predicted_probability'] <= prob_range[1])
        ]
        
        st.dataframe(filtered_df, use_container_width=True)
        
        csv = filtered_df.to_csv(index=False)
        st.download_button("📥 Download Predictions Data", csv, "predictions.csv", "text/csv")
        
        # Analytics
        st.subheader("Prediction Distribution")
        fig = px.histogram(predictions_df, x='predicted_probability', nbins=20, 
                          title='Distribution of Predicted Probabilities')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No predictions recorded yet")

# Tab 5: Chats
with tab5:
    st.header("Chat History")
    
    conn = get_db_connection()
    chats_df = pd.read_sql_query('''
        SELECT c.chat_id, u.email, c.user_message, c.bot_response,
               datetime(c.chat_date, 'localtime') as chat_date
        FROM chat_history c
        LEFT JOIN users u ON c.user_id = u.user_id
        ORDER BY c.chat_date DESC
    ''', conn)
    conn.close()
    
    if not chats_df.empty:
        # Search in chats
        search_term = st.text_input("Search in messages", "")
        
        filtered_df = chats_df
        if search_term:
            filtered_df = chats_df[
                chats_df['user_message'].str.contains(search_term, case=False, na=False) |
                chats_df['bot_response'].str.contains(search_term, case=False, na=False)
            ]
        
        st.dataframe(filtered_df, use_container_width=True)
        
        csv = filtered_df.to_csv(index=False)
        st.download_button("📥 Download Chat Data", csv, "chats.csv", "text/csv")
        
        # Chat statistics
        st.subheader("Chat Activity")
        chats_by_date = chats_df.groupby(chats_df['chat_date'].str[:10]).size()
        st.bar_chart(chats_by_date)
    else:
        st.info("No chat history recorded yet")

# Tab 6: Leads
with tab6:
    st.header("Leads / Inquiries")
    
    conn = get_db_connection()
    leads_df = pd.read_sql_query('''
        SELECT lead_id, name, email, phone, district, preferred_stream,
               budget_range, status, datetime(created_at, 'localtime') as created_at
        FROM leads
        ORDER BY created_at DESC
    ''', conn)
    conn.close()
    
    if not leads_df.empty:
        # Status update functionality
        st.subheader("Update Lead Status")
        lead_to_update = st.selectbox("Select Lead", leads_df['lead_id'].tolist())
        new_status = st.selectbox("New Status", ['New', 'Contacted', 'Follow-up', 'Converted', 'Lost'])
        
        if st.button("Update Status"):
            conn = get_db_connection()
            c = conn.cursor()
            c.execute('UPDATE leads SET status = ? WHERE lead_id = ?', (new_status, lead_to_update))
            conn.commit()
            conn.close()
            st.success(f"Lead {lead_to_update} status updated to {new_status}")
            st.rerun()
        
        st.markdown("---")
        st.dataframe(leads_df, use_container_width=True)
        
        csv = leads_df.to_csv(index=False)
        st.download_button("📥 Download Leads Data", csv, "leads.csv", "text/csv")
        
        # Lead statistics
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Leads by Stream")
            stream_counts = leads_df['preferred_stream'].value_counts()
            st.bar_chart(stream_counts)
        with col2:
            st.subheader("Leads by Status")
            status_counts = leads_df['status'].value_counts()
            st.bar_chart(status_counts)
    else:
        st.info("No leads recorded yet")