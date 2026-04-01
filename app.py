import streamlit as st
import pandas as pd
import pytesseract
from PIL import Image
import re
import matplotlib.pyplot as plt

# 🔹 Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

st.title("AI Health Report Analyzer")

# -----------------------------
# USER INPUT
# -----------------------------
age = st.number_input("Enter Age", 10, 80)
gender = st.selectbox("Gender", ["Male", "Female"])
height = st.number_input("Enter Height (cm)", 100, 220)
weight = st.number_input("Enter Weight (kg)", 30, 150)

uploaded_file = st.file_uploader("Upload Medical Report", type=["jpg","png","jpeg"])

# -----------------------------
# LOAD DATASET
# -----------------------------
df = pd.read_csv("data1.csv")
df.columns = df.columns.str.strip()

# -----------------------------
# OCR FUNCTION
# -----------------------------
def extract_values(text):
    hb = re.search(r'Hemoglobin[:\s]*([0-9.]+)', text, re.IGNORECASE)
    sugar = re.search(r'(Glucose|Sugar)[:\s]*([0-9.]+)', text, re.IGNORECASE)
    tsh = re.search(r'TSH[:\s]*([0-9.]+)', text, re.IGNORECASE)
    chol = re.search(r'Cholesterol[:\s]*([0-9.]+)', text, re.IGNORECASE)

    hb_val = float(hb.group(1)) if hb else 12
    sugar_val = float(sugar.group(2)) if sugar else 100
    tsh_val = float(tsh.group(1)) if tsh else 3
    chol_val = float(chol.group(1)) if chol else 180

    return hb_val, sugar_val, tsh_val, chol_val

# -----------------------------
# MAIN PROCESS
# -----------------------------
if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Report")

    # OCR
    text = pytesseract.image_to_string(image)

    st.subheader("Extracted Text")
    st.write(text)

    # Extract values
    hb, sugar, tsh, chol = extract_values(text)

    st.subheader("Extracted Values")
    st.write(f"Hemoglobin: {hb}")
    st.write(f"Sugar: {sugar}")
    st.write(f"TSH: {tsh}")
    st.write(f"Cholesterol: {chol}")

    # -----------------------------
    # BMI CALCULATION
    # -----------------------------
    bmi = weight / ((height / 100) ** 2)

    if bmi < 18.5:
        bmi_status = "Underweight"
    elif bmi < 25:
        bmi_status = "Normal"
    elif bmi < 30:
        bmi_status = "Overweight"
    else:
        bmi_status = "Obese"

    st.subheader("Body Analysis")
    st.write(f"BMI: {round(bmi,2)}")
    st.write(f"Status: {bmi_status}")

    # -----------------------------
    # GET AGE DATA
    # -----------------------------
    row = df[df['Age'] == age]

    if row.empty:
        st.error("Age not found in dataset")
    else:
        row = row.iloc[0]

        hb_min, hb_max = row['Hb_min'], row['Hb_max']
        sugar_min, sugar_max = row['Sugar_min'], row['Sugar_max']
        tsh_min, tsh_max = row['TSH_min'], row['TSH_max']
        chol_min, chol_max = row['Chol_min'], row['Chol_max']

        st.subheader("Analysis Result")

        # -----------------------------
        # CHECK FUNCTION
        # -----------------------------
        def check(value, min_val, max_val):
            if value < min_val:
                return "Low"
            elif value > max_val:
                return "High"
            else:
                return "Normal"

        hb_status = check(hb, hb_min, hb_max)
        sugar_status = check(sugar, sugar_min, sugar_max)
        tsh_status = check(tsh, tsh_min, tsh_max)
        chol_status = check(chol, chol_min, chol_max)

        st.write(f"Hemoglobin: {hb_status}")
        st.write(f"Sugar: {sugar_status}")
        st.write(f"TSH: {tsh_status}")
        st.write(f"Cholesterol: {chol_status}")

        # -----------------------------
        # GRAPH (FIXED SINGLE GRAPH)
        # -----------------------------
        st.subheader("Health Parameter Visualization")

        parameters = ["Hb", "Sugar", "TSH", "Cholesterol", "BMI"]
        values = [hb, sugar, tsh, chol, bmi]

        status_list = [hb_status, sugar_status, tsh_status, chol_status, bmi_status]

        # Color logic
        colors = []
        for status in status_list:
            if status == "Normal":
                colors.append("green")
            else:
                colors.append("red")

        fig, ax = plt.subplots()
        bars = ax.bar(parameters, values, color=colors)

        # Value labels
        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, yval + 1, round(yval,2), ha='center')

        ax.set_title("Health Overview (Red = Abnormal, Green = Normal)")
        ax.set_ylabel("Values")

        st.pyplot(fig)

        # -----------------------------
        # SUGGESTIONS
        # -----------------------------
        st.subheader("Suggestions")

        if hb_status == "Low":
            st.write("Increase iron-rich foods")

        if sugar_status == "High":
            st.write("Reduce sugar intake and exercise")

        if tsh_status == "High":
            st.write("Consult doctor for thyroid check")

        if chol_status == "High":
            st.write("Avoid oily food and maintain diet")

        if bmi_status == "Underweight":
            st.write("Increase calorie intake")

        elif bmi_status == "Overweight":
            st.write("Exercise regularly and control diet")

        elif bmi_status == "Obese":
            st.write("Consult doctor and follow strict diet plan")

        # -----------------------------
        # NORMAL CASE MESSAGE
        # -----------------------------
        if (hb_status == "Normal" and 
            sugar_status == "Normal" and 
            tsh_status == "Normal" and 
            chol_status == "Normal" and 
            bmi_status == "Normal"):

            st.success("🎉 All parameters are normal. Keep maintaining a healthy lifestyle!")
