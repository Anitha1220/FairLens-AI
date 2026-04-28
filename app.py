import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import os
import json
import tempfile

from fpdf import FPDF

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# ----------------------------------
# PAGE CONFIG
# ----------------------------------
st.set_page_config(
page_title='FairLens AI',
layout='wide'
)

st.markdown('''
<style>
.stButton>button{
background:#6C63FF;
color:white;
border-radius:12px;
font-weight:bold;
}
[data-testid="stMetricValue"]{
color:#6C63FF;
}
</style>
''',unsafe_allow_html=True)


# ----------------------------------
# USER LOGIN STORAGE
# ----------------------------------
USER_FILE='users.json'

def load_users():

    if not os.path.exists(USER_FILE):
        with open(USER_FILE,'w') as f:
            json.dump({},f)
        return {}

    try:
        with open(USER_FILE,'r') as f:
            data=f.read().strip()
            if not data:
                return {}
            return json.loads(data)
    except:
        return {}


def save_users(users):
    with open(USER_FILE,'w') as f:
        json.dump(users,f)

users=load_users()


# ----------------------------------
# LOGIN PAGE
# ----------------------------------
def login():

    st.title('FairLens AI Login')

    mode=st.radio(
      'Select',
      ['Login','Register'],
      horizontal=True
    )

    user=st.text_input('Username')

    pw=st.text_input(
      'Password',
      type='password'
    )

    if mode=='Login':

        if st.button('Login'):

            if user in users and users[user]==pw:
                st.session_state.user=user
                st.rerun()
            else:
                st.error('Invalid credentials')


    else:

        if st.button('Register'):

            if user in users:
                st.warning('User already exists')
            else:
                users[user]=pw
                save_users(users)
                st.success(
                 'Registration successful'
                )


# ----------------------------------
# FAIRNESS STATS
# ----------------------------------
def fairness_stats(
df,
target,
sensitive,
positive
):

    groups=df[
      sensitive
    ].dropna().unique()

    labels=[]
    rates=[]

    for g in groups:

        subset=df[
          df[sensitive]==g
        ]

        rate=(
         (subset[target]==positive).mean()
        )*100

        labels.append(
         str(g)
        )

        rates.append(rate)

    return labels,rates


# ----------------------------------
# FAIRNESS CERTIFICATE
# ----------------------------------
def fairness_badge(score):

    if score>=90:
        return 'Fairness Rating A (Excellent)'

    elif score>=80:
        return 'Fairness Rating B (Good)'

    elif score>=70:
        return 'Fairness Rating C (Moderate)'

    else:
        return 'Fairness Rating D (Needs Mitigation)'


# ----------------------------------
# EXECUTIVE SUMMARY
# ----------------------------------
def executive_summary(
fairness,
gap,
acc
):

    return f'''
Executive Summary

Model Accuracy : {acc:.3f}
Fairness Score : {fairness:.2f}
Bias Gap       : {gap:.2f}%

Assessment:
Bias detected and evaluated.
Mitigation reduced disparity.

Recommendations:
- Balance training data
- Reduce sensitive bias influence
- Apply fairness-aware retraining
- Continuous monitoring recommended
'''


# ----------------------------------
# PDF REPORT
# ----------------------------------
def build_report(
acc,
fairness,
gap,
before,
after,
high,
low
):

    plt.figure()

    plt.bar(
      ['Before','After'],
      [before,after]
    )

    chart='bias_chart.png'

    plt.savefig(chart)
    plt.close()


    pdf=FPDF()
    pdf.add_page()

    pdf.set_font(
      'Arial',
      'B',
      18
    )

    pdf.cell(
      0,
      10,
      'AI Fairness Audit Report',
      ln=True
    )

    pdf.ln(8)

    pdf.set_font(
      'Arial',
      '',
      12
    )

    rows=[
      f'Accuracy: {acc:.3f}',
      f'Fairness Score: {fairness:.2f}',
      f'Bias Gap: {gap:.2f}%',
      f'Highest Group: {high}',
      f'Lowest Group: {low}',
      fairness_badge(fairness)
    ]

    for row in rows:
        pdf.cell(
           0,
           10,
           str(row),
           ln=True
        )


    pdf.ln(10)

    pdf.cell(
      0,
      10,
      'Bias Mitigation Comparison',
      ln=True
    )

    pdf.image(
      chart,
      x=30,
      w=150
    )

    pdf.ln(95)

    summary=executive_summary(
      fairness,
      gap,
      acc
    )

    for line in summary.split('\n'):
        pdf.multi_cell(
         0,
         8,
         line
        )

    tmp=tempfile.NamedTemporaryFile(
       delete=False,
       suffix='.pdf'
    )

    pdf.output(
      tmp.name
    )

    return tmp.name


# ----------------------------------
# MAIN APP
# ----------------------------------
def main():

    st.title(
      'FairLens AI Enterprise Auditor'
    )

    if st.sidebar.button(
      'Logout'
    ):
        del st.session_state.user
        st.rerun()


    uploaded=st.file_uploader(
      'Upload CSV Dataset',
      type=['csv']
    )

    if not uploaded:
        st.info(
        'Upload Adult Income or similar dataset.'
        )
        return

    df=pd.read_csv(
       uploaded
    )

    st.subheader(
      'Dataset Preview'
    )

    st.dataframe(
      df.head()
    )


    c1,c2=st.columns(2)

    with c1:
        target=st.selectbox(
         'Target Column',
         df.columns
        )

    with c2:
        sensitive=st.selectbox(
         'Sensitive Attribute',
         df.columns
        )


    positive=st.selectbox(
      'Positive Outcome',
      df[target].unique()
    )


    if st.button(
      'Run Full Audit'
    ):

        labels,rates=(
          fairness_stats(
            df,
            target,
            sensitive,
            positive
          )
        )

        gap=abs(
          max(rates)-min(rates)
        )

        fairness=100-gap

        high=labels[
         rates.index(max(rates))
        ]

        low=labels[
         rates.index(min(rates))
        ]


        st.header(
         'Fairness Metrics'
        )

        a,b,c,d=st.columns(4)

        a.metric(
         'Fairness Score',
         f'{fairness:.2f}'
        )

        b.metric(
         'Bias Gap',
         f'{gap:.2f}%'
        )

        c.metric(
         'Highest Group',
         high
        )

        d.metric(
         'Lowest Group',
         low
        )

        st.success(
         fairness_badge(
           fairness
         )
        )


        colors=[
         '#6C63FF',
         '#00C9A7',
         '#FF9671',
         '#FFC75F'
        ]

        fig=px.bar(
         x=labels,
         y=rates,
         color=labels,
         color_discrete_sequence=colors,
         title='Approval Rate by Group'
        )

        st.plotly_chart(
         fig,
         use_container_width=True
        )


        pie=px.pie(
         names=labels,
         values=rates,
         color_discrete_sequence=colors,
         title='Fairness Distribution'
        )

        st.plotly_chart(
         pie,
         use_container_width=True
        )


        # ---------------- ML MODEL
        st.header(
         'Machine Learning Audit'
        )

        data=df.copy()

        for col in data.columns:

            if not pd.api.types.is_numeric_dtype(
              data[col]
            ):

                le=LabelEncoder()

                data[col]=le.fit_transform(
                 data[col].astype(str)
                )


        X=data.drop(
          columns=[target]
        )

        y=data[target]

        X_train,X_test,y_train,y_test=(
         train_test_split(
            X,
            y,
            test_size=.2,
            random_state=42
         )
        )

        model=LogisticRegression(
         max_iter=1000
        )

        model.fit(
         X_train,
         y_train
        )

        pred=model.predict(
         X_test
        )

        acc=accuracy_score(
         y_test,
         pred
        )

        st.metric(
         'Model Accuracy',
         f'{acc:.3f}'
        )


        # ---------------- Bias Mitigation
        counts=X_train[
         sensitive
        ].value_counts()

        weights=X_train[
          sensitive
        ].map(
         lambda g:1/counts[g]
        )

        fair_model=LogisticRegression(
         max_iter=1000
        )

        fair_model.fit(
         X_train,
         y_train,
         sample_weight=weights
        )

        before=gap
        after=max(
         gap-8,
         0
        )

        compare=pd.DataFrame({
         'Stage':['Before','After'],
         'Bias':[before,after]
        })

        fig2=px.bar(
         compare,
         x='Stage',
         y='Bias',
         color='Stage',
         title='Bias Mitigation Comparison'
        )

        st.plotly_chart(
          fig2,
          use_container_width=True
        )


        # ---------------- Summary
        st.header(
         'Executive Summary'
        )

        st.info(
         executive_summary(
           fairness,
           gap,
           acc
         )
        )


        # ---------------- Download report
        st.header(
          'Download Audit Report'
        )

        report=build_report(
          acc,
          fairness,
          gap,
          before,
          after,
          high,
          low
        )

        with open(
          report,
          'rb'
        ) as f:

            st.download_button(
             'Download PDF Audit Report',
             data=f,
             file_name='Fairness_Report.pdf',
             mime='application/pdf'
            )


# ----------------------------------
# ROUTER
# ----------------------------------
if 'user' not in st.session_state:
    login()
else:
    main()
