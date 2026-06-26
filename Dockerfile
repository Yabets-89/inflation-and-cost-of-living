FROM apache/airflow:3.2.2
COPY requirements.txt /
RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" -r /requirements.txt

#RUN apk update \
#  && apk add \
#    build-base \
#    postgresql \
#    postgresql-dev \
#    libpq

#RUN mkdir /app
#WORKDIR /app
#COPY ./requirements.txt .
#RUN pip install -r requirements.txt

#ENV PYTHONUNBUFFERED 1

#COPY . .