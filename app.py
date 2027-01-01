
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

st.set_page_config(page_title="TaskNova", page_icon="🚀", layout="wide")

st.markdown("""
<style>
.stApp {background:#0b1020;color:#f1f5f9;}
.block-container {max-width:1250px;padding-top:2rem;}
[data-testid="stSidebar"] {background:#111827;}
h1,h2,h3 {color:#f8fafc!important;}
div[data-testid="stMetric"] {
    background:#151d30;
    border:1px solid #293449;
    padding:17px;
    border-radius:14px;
}
.stButton button {
    background:#7657f6;color:white;border:0;
    border-radius:9px;font-weight:600;
}
.stTextInput input,.stTextArea textarea {
    background:#151d30;color:white;
}
</style>
""", unsafe_allow_html=True)

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "goals" not in st.session_state:
    st.session_state.goals = []

def add_task(title, category, priority, due):
    st.session_state.tasks.append({
        "id": len(st.session_state.tasks) + 1,
        "title": title,
        "category": category,
        "priority": priority,
        "due": due,
        "status": "Pending"
    })

tasks = st.session_state.tasks
completed = sum(t["status"] == "Completed" for t in tasks)
pending = len(tasks) - completed
progress = completed / len(tasks) if tasks else 0

with st.sidebar:
    st.title("🚀 TaskNova")
    st.caption("Your personal productivity space")
    page = st.radio("WORKSPACE", [
        "Dashboard", "Task Manager", "Daily Planner",
        "Goal Tracker", "Priority Board", "Analytics"
    ])
    st.divider()
    st.metric("Total Tasks", len(tasks))
    st.metric("Completed", completed)

if page == "Dashboard":
    st.title("Good day! 👋")
    st.write("Make today count. One task at a time.")
    st.caption(date.today().strftime("%A, %d %B %Y"))

    a,b,c,d = st.columns(4)
    a.metric("Total Tasks", len(tasks))
    b.metric("Completed", completed)
    c.metric("Pending", pending)
    d.metric("Progress", f"{progress*100:.0f}%")

    st.progress(progress)
    st.subheader("Your productivity overview")

    if tasks:
        df = pd.DataFrame(tasks)
        counts = df["status"].value_counts().reset_index()
        counts.columns = ["Status", "Count"]
        fig = px.pie(counts, names="Status", values="Count",
                     hole=0.65, title="Task Completion")
        fig.update_layout(
            paper_bgcolor="#151d30",
            plot_bgcolor="#151d30",
            font_color="white"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Recent tasks")
        st.dataframe(df[["title","category","priority","due","status"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("Your workspace is empty. Add your first task!")

elif page == "Task Manager":
    st.title("✅ Task Manager")
    st.write("Create and manage everything you need to get done.")

    with st.form("task_form", clear_on_submit=True):
        title = st.text_input("Task title", placeholder="e.g. Complete Python project")
        category = st.selectbox("Category", [
            "Study", "Work", "Personal", "Project", "Other"
        ])
        priority = st.selectbox("Priority", ["High", "Medium", "Low"])
        due = st.date_input("Due date", value=date.today())
        submitted = st.form_submit_button("＋ Add Task")

        if submitted:
            if title.strip():
                add_task(title.strip(), category, priority, due)
                st.success("Task added!")
                st.rerun()
            else:
                st.warning("Please enter a task title.")

    st.divider()
    st.subheader("All Tasks")

    if tasks:
        for task in tasks:
            with st.container(border=True):
                col1, col2, col3 = st.columns([4,2,1])
                with col1:
                    st.markdown(f"**{task['title']}**")
                    st.caption(f"{task['category']} • Due: {task['due']}")
                with col2:
                    st.caption(f"Priority: {task['priority']}")
                    new_status = st.selectbox(
                        "Status",
                        ["Pending", "Completed"],
                        index=0 if task["status"] == "Pending" else 1,
                        key=f"status_{task['id']}",
                        label_visibility="collapsed"
                    )
                    task["status"] = new_status
                with col3:
                    if st.button("🗑️", key=f"delete_{task['id']}"):
                        st.session_state.tasks.remove(task)
                        st.rerun()
    else:
        st.info("No tasks yet. Add one above!")

elif page == "Daily Planner":
    st.title("📅 Daily Planner")
    selected = st.date_input("Choose a date", value=date.today())
    day_tasks = [t for t in tasks if t["due"] == selected]

    st.subheader(f"Schedule for {selected.strftime('%d %B %Y')}")

    if day_tasks:
        for task in day_tasks:
            symbol = "✅" if task["status"] == "Completed" else "⏳"
            st.markdown(f"{symbol} **{task['title']}** — {task['priority']}")
    else:
        st.info("No tasks scheduled for this date.")

    st.caption(f"{len(day_tasks)} task(s) scheduled")

elif page == "Goal Tracker":
    st.title("🎯 Goal Tracker")
    st.write("Turn your ambitions into measurable progress.")

    with st.form("goal_form", clear_on_submit=True):
        goal = st.text_input("Goal name", placeholder="e.g. Learn Python")
        target = st.number_input("Target value", min_value=1, value=10)
        unit = st.text_input("Unit", value="Days")
        submitted = st.form_submit_button("Create Goal")

        if submitted:
            if goal.strip():
                st.session_state.goals.append({
                    "name": goal.strip(),
                    "target": target,
                    "unit": unit,
                    "current": 0
                })
                st.success("Goal created!")
                st.rerun()
            else:
                st.warning("Enter a goal name.")

    st.divider()
    for i, goal in enumerate(st.session_state.goals):
        with st.container(border=True):
            st.markdown(f"**{goal['name']}**")
            st.caption(f"Target: {goal['target']} {goal['unit']}")
            value = st.number_input(
                "Current progress",
                min_value=0,
                max_value=int(goal["target"]),
                value=int(goal["current"]),
                key=f"goal_{i}"
            )
            goal["current"] = value
            st.progress(value / goal["target"])
            st.caption(f"{value} / {goal['target']} {goal['unit']}")
            if value == goal["target"]:
                st.success("Goal achieved! 🎉")

elif page == "Priority Board":
    st.title("🔥 Priority Board")
    st.write("Focus on what matters most.")

    for priority in ["High", "Medium", "Low"]:
        matching = [t for t in tasks if t["priority"] == priority]
        st.subheader(f"{priority} Priority · {len(matching)}")
        if matching:
            for task in matching:
                symbol = "✅" if task["status"] == "Completed" else "⏳"
                st.markdown(f"- {symbol} **{task['title']}** · {task['due']}")
        else:
            st.caption("Nothing here yet.")

elif page == "Analytics":
    st.title("📈 Productivity Analytics")

    if tasks:
        df = pd.DataFrame(tasks)
        c1,c2,c3 = st.columns(3)
        c1.metric("Completion Rate", f"{progress*100:.1f}%")
        c2.metric("Pending Tasks", pending)
        c3.metric("Goals Created", len(st.session_state.goals))

        status_data = df["status"].value_counts().reset_index()
        status_data.columns = ["Status", "Tasks"]
        fig = px.bar(status_data, x="Status", y="Tasks",
                     color="Status", title="Task Status")
        fig.update_layout(paper_bgcolor="#151d30",
                          plot_bgcolor="#151d30",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

        priority_data = df["priority"].value_counts().reset_index()
        priority_data.columns = ["Priority", "Tasks"]
        fig2 = px.bar(priority_data, x="Priority", y="Tasks",
                      title="Tasks by Priority")
        fig2.update_layout(paper_bgcolor="#151d30",
                           plot_bgcolor="#151d30",
                           font_color="white")
        st.plotly_chart(fig2, use_container_width=True)

        st.download_button(
            "⬇️ Export Tasks as CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="tasknova_tasks.csv",
            mime="text/csv"
        )
    else:
        st.info("Add some tasks to unlock your analytics.")

st.divider()
st.caption("TaskNova • Plan smarter. Achieve more. 🚀")
