FROM php:8.4-apache
ENV ASSX_DATA_DIR=/var/lib/assx-data
COPY public/ /var/www/html/
COPY start-assx.sh /usr/local/bin/start-assx
RUN chmod +x /usr/local/bin/start-assx && mkdir -p /var/lib/assx-data && chown www-data:www-data /var/lib/assx-data && printf '%s\n' 'ServerName localhost' 'SetEnvIf X-Forwarded-Proto "^https$" HTTPS=on' > /etc/apache2/conf-enabled/assx.conf && printf '%s\n' 'expose_php=Off' 'display_errors=Off' 'session.use_strict_mode=1' > /usr/local/etc/php/conf.d/assx.ini
EXPOSE 80
CMD ["/usr/local/bin/start-assx"]
