FROM nginx:alpine

COPY conf/default.conf /etc/nginx/conf.d/default.conf
COPY html/index.html /var/www/streamlit/index.html

RUN mkdir -p /var/www/certbot

EXPOSE 80 443
