# AI IoT MQTT Server

Backend server developed with **FastAPI** for AI-enabled IoT applications.

## Features

- REST API using FastAPI
- MQTT communication
- Machine Learning inference
- Environment variable configuration
- Data processing using NumPy and Pandas

---

## Technologies

- Python 3.11+
- FastAPI
- Uvicorn
- NumPy
- Pandas
- SciPy
- Scikit-learn
- Joblib
- Paho MQTT
- Python-dotenv

---

## Installation

Clone repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
```

Move into project

```bash
cd <your-repository>
```

Create virtual environment

```bash
python -m venv .venv
```

Activate virtual environment

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Run

```bash
uvicorn main:app --reload
```

or

```bash
python main.py
```

---

## Project Structure

```
project/
│
├── app/
├── models/
├── routers/
├── services/
├── utils/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

---

## Environment Variables

Create a `.env` file.

Example

```
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_USERNAME=user
MQTT_PASSWORD=password
```

---

## Dependencies

See `requirements.txt`.

---

## License

MIT License