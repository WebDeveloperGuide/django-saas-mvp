import multiprocessing

bind = "0.0.0.0:8000"
workers = min(4, (multiprocessing.cpu_count() or 1) * 2 + 1)
worker_class = "uvicorn.workers.UvicornWorker"
timeout = 120
keepalive = 5
errorlog = "-"
accesslog = "-"
loglevel = "info"
