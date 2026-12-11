FROM php:8.4-apache
ENV ASSX_DATA_DIR=/var/lib/assx-data ASSX_ENV=production
COPY public/ /var/www/html/
COPY private/ /var/www/private/
COPY start-assx.sh /usr/local/bin/start-assx
RUN chmod 755 /usr/local/bin/start-assx && mkdir -p /var/lib/assx-data && chown www-data:www-data /var/lib/assx-data \
 && a2dismod mpm_event mpm_worker && a2enmod mpm_prefork headers \
 && printf '%s\n' 'ServerName localhost' 'ServerTokens Prod' 'ServerSignature Off' 'TraceEnable Off' 'DirectoryIndex index.php index.html' 'Header always set X-Content-Type-Options nosniff' 'Header always set X-Frame-Options DENY' 'Header always set Referrer-Policy no-referrer' 'Header always set X-Robots-Tag "noindex, nofollow"' '<Directory /var/www/html>' 'Options -Indexes' 'AllowOverride None' 'LimitRequestBody 65536' '</Directory>' > /etc/apache2/conf-enabled/assx.conf \
 && printf '%s\n' 'expose_php=Off' 'display_errors=Off' 'log_errors=On' 'session.use_strict_mode=1' 'session.use_only_cookies=1' 'post_max_size=64K' 'upload_max_filesize=32K' 'max_input_vars=100' > /usr/local/etc/php/conf.d/assx.ini
EXPOSE 80
CMD ["/usr/local/bin/start-assx"]
