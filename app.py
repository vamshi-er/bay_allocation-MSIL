from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

BAYS_FILE = "bays.json"
HISTORY_FILE = "history.json"

def read_bays():
    with open(BAYS_FILE, "r") as f:
        return json.load(f)

def write_bays(data):
    with open(BAYS_FILE, "w") as f:
        json.dump(data, f, indent=4)

def read_history():
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)

def write_history(data):
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/state")
def state():
    return jsonify({
        "bays": read_bays(),
        "cars": read_history()
    })

@app.route("/add_car", methods=["POST"])
def add_car():
    plate = request.json["plate"].upper()
    data = read_history()
    bays = read_bays()

    print(f"[ADD REQUEST] Plate: {plate}")

    # if plate is already in a bay, block it
    if plate in bays.values():
        print(f"[BLOCKED] {plate} is currently in a bay")
        return jsonify(ok=False, msg="Plate is currently in a bay")

    # register once in available_cars
    if plate not in data["available_cars"]:
        data["available_cars"].append(plate)
        print(f"[REGISTERED] {plate} added to available_cars")

    # block duplicate in job_queue
    if plate in data["job_queue"]:
        print(f"[BLOCKED] {plate} already in job_queue")
        return jsonify(ok=False, msg="Plate already in Allocate list")

    # add to job_queue
    data["job_queue"].append(plate)
    print(f"[QUEUED] {plate} added to job_queue")

    write_history(data)
    return jsonify(ok=True)



@app.route("/allocate", methods=["POST"])
def allocate():
    bay = request.json["bay"]
    plate = request.json["plate"]

    bays = read_bays()
    data = read_history()

    bays[bay] = plate

    # remove ONLY ONE job from queue
    data["job_queue"].remove(plate)

    data[bay]["total_in"] += 1
    data[bay]["history"].append({"type": "IN", "plate": plate})

    write_bays(bays)
    write_history(data)
    return jsonify(ok=True)

@app.route("/free_bay", methods=["POST"])
def free_bay():
    bay = request.json["bay"]

    bays = read_bays()
    data = read_history()

    plate = bays[bay]
    if plate:
        data[bay]["total_out"] += 1
        data[bay]["history"].append({"type": "OUT", "plate": plate})

    bays[bay] = None

    write_bays(bays)
    write_history(data)
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(debug=True)
