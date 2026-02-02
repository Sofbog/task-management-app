FROM grafana/grafana:10.2.0

ENV GF_SECURITY_ADMIN_USER=admin
ENV GF_SECURITY_ADMIN_PASSWORD=admin
ENV GF_USERS_ALLOW_SIGN_UP=false

COPY provisioning/datasources/datasources.yml /etc/grafana/provisioning/datasources/
COPY provisioning/dashboards/dashboards.yml /etc/grafana/provisioning/dashboards/
COPY provisioning/dashboards/json/ /etc/grafana/provisioning/dashboards/json/

EXPOSE 3000

USER grafana
