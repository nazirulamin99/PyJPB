# FROM conda/miniconda3
# RUN conda create -n env python=3.9
# RUN echo "source activate env" > ~/.bashrc
# ENV PATH /opt/conda/envs/env/bin:$PATH

FROM python:3.10


WORKDIR /pyjpb

COPY requirements.txt .


RUN pip install -r requirements.txt



COPY ./app ./app

EXPOSE 3838

CMD ["python", "./app/main.py"]