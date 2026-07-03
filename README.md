# Mould Risk Proof of Concept

This small proof-of-concept uses the UCI Appliances Energy Prediction dataset, which includes indoor temperature and relative humidity readings from multiple rooms in a low-energy house.

The script flags potential mould-risk moments when:
- relative humidity is >= 70%, and
- indoor temperature is between 15 and 30°C.

This is a simple screening rule, not a certified mould model. It is useful as an application portfolio example for indoor environmental quality, smart housing, sensor data, and predictive maintenance research.

Run:
```bash
python mould_risk_poc.py
```

Required package:
```bash
pip install pandas
```
