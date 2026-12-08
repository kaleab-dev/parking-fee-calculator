# Parking Fee Calculator

A small website that tells you how much you must pay for parking.
You type how many hours and minutes you parked, and it shows the price in Euros.

---

## 1. What does the project do?

1. You open the website in your browser.
2. You type the **hours** and the **minutes** you parked.
3. You click the button.
4. The website shows the total price, for example: `The total amount is 7.00 Euros.`

### How the price is calculated

| Time parked | Price |
|---|---|
| Up to 2 hours | 3 Euros for each hour |
| More than 2 hours, up to 5 hours | 6 Euros for the first 2 hours, then 2 Euros for each extra hour |
| More than 5 hours, up to 24 hours | 15 Euros (one flat price) |

Examples:
- 1 hour 30 minutes = 4.50 Euros
- 2 hours 30 minutes = 7.00 Euros
- 5 hours 0 minutes = 12.00 Euros
- 8 hours 0 minutes = 15.00 Euros

### What is not allowed

The program shows `Invalid Input` if:
- the hours or minutes are negative
- the minutes are 60 or more
- both hours and minutes are 0
- the time is more than 24 hours
- you type letters instead of numbers

---

## 2. How does it work?

```
Browser (index.html)
      |
      |  sends hours and minutes
      v
Python server (server.py)
      |
      |  starts a Docker container
      v
Docker container with the C program (parking.c)
      |
      |  calculates the price
      v
Answer goes back to the browser
```

In simple words: the web page asks the Python server, the Python server asks the
C program (inside Docker), and the answer comes back to the page.

---

## 3. What do the files do?

| File | What it does |
|---|---|
| `parking.c` | The C program. It does the real calculation and checks if the input is correct. |
| `Dockerfile` | The recipe that builds a Docker image from `parking.c`. The image is called `parking:1.0`. |
| `server.py` | A small Python web server. It shows the website and sends the hours and minutes to the C program. |
| `index.html` | The web page with the form where you type the hours and minutes. |
| `styles.css` | The colors and design of the web page. |
| `Job.yaml` | A Kubernetes file that runs the calculation **one time** (with 2 hours 30 minutes). |
| `CronJob.yaml` | A Kubernetes file that runs the calculation **again and again, every minute** (with 5 hours 0 minutes). It is like an automatic check that the program still works. |
| `test.sh` | A test script for the C program (through docker). It checks one normal case and one wrong input. |
| `test-web.sh` | A test script for the website. It sends 8 requests to the running server and checks the answers. |
| `.github/workflows/ci.yml` | ci.yml	GitHub runs this automatically. It builds the Docker image and runs test.sh. |
| `.github/workflows/ci-website.yml` | ci-website.yml	GitHub runs this automatically. It builds the image, starts the Python server and runs test-web.sh. |
| `.gitignore` | Tells Git which files to leave out of the repository. |
| `README.md` | This file, whcih describes the project overall. |

---

## 4. The tools we used

- **C**: the programming language used for the calculation.
- **Docker**: puts our C program in a small box (a *container*) so it runs the same way on every computer or Operating System.
- **Kubernetes**: a tool that runs containers for us. We use it to run the calculation as a *Job* (one time) and as a *CronJob* (every minute).
- **Python**: used to write the small web server.
- **GitHub Actions**: runs our tests automatically on GitHub.

---

## 5. How to run it

### What you need first
- Docker
- Python 3
- A local Kubernetes (for example Minikube) if you want to try the Kubernetes files

### Step 1: Build the Docker image

```bash
docker build -t parking:1.0 .
```

### Step 2: Try the C program alone (optional)

```bash
docker run --rm parking:1.0 2 30
```

You should see: `The total amount is 7.00 Euros.`

### Step 3: Start the website

```bash
python3 server.py
```

Now open this address in your browser:

```
http://localhost:8000
```

Type the hours and minutes and click the button.

To stop the server, press `Ctrl + C` in the terminal.

### Step 4: Run the tests

```bash
./test.sh
./test-web.sh
```

If a test works you will see a green check mark. If it fails you will see a red cross.

### Step 5: Run it on Kubernetes

The Kubernetes files use the local image `parking:1.0` (they do not download it from the internet).
So the image must be built **inside** your Kubernetes. With Minikube you can do:

```bash
eval $(minikube docker-env)
docker build -t parking:1.0 .
```

Then run the files:

```bash
kubectl apply -f Job.yaml
kubectl apply -f CronJob.yaml
```

Look at the results:

```bash
kubectl get jobs
kubectl get pods
kubectl logs job/parking-calculation-job
```

To remove them when you are done:

```bash
kubectl delete -f Job.yaml
kubectl delete -f CronJob.yaml
```

---

## 6. Extra: the /metrics page

The server also has a page at `http://localhost:8000/metrics`.
It shows how many calculations worked, how many failed, and how much time they took.
Tools like Prometheus can read this page to watch the program.

---

