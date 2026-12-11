FROM ubuntu:22.04
# Start with Ubuntu 22

USER root

# Set environment variables to make installations non-interactive
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

# Update package lists and install basic packages first
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    gnupg \
    lsb-release \
    software-properties-common \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Add Python 3.13 repository and install Python packages
RUN add-apt-repository ppa:deadsnakes/ppa \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
    python3.13 \
    python3.13-dev \
    python3.13-venv \
    python3-pip \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    make \
    gcc \
    build-essential \
    mime-support \
    libgdal-dev \
    dos2unix \
    nano \
    git \
    postgresql-client-14 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# VIPS so big tiff can work
RUN apt-get -y update 
RUN apt-get -y upgrade
RUN apt-get -y install libvips42 
RUN apt-get -y install libvips-tools libvips-doc
RUN apt-get clean

# set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set up a virtual environment to use for all later commands.
RUN python3.13 -m venv /opt/venv \
    && . /opt/venv/bin/activate \
    && pip install --upgrade pip
# Make sure we use the virtualenv:
ENV PATH="/opt/venv/bin:$PATH"

## Setting default environment variables
ARG ARCHES_ROOT
# The name of the arches project
ARG ARCHES_PROJECT
# Project specific paths
ARG APP_ROOT
ARG APP_COMP_FOLDER
ARG UPLOADED_FILES_FOLDER

# settings_local.py provides the DB credentials, etc. to the Arches project.
ENV SETTINGS_PATH=${APP_COMP_FOLDER}/settings.py
ENV SETTINGS_LOCAL_PATH=${APP_COMP_FOLDER}/settings_local.py
ENV CELERY_PATH=${APP_COMP_FOLDER}/celery.py
ENV URLS_PATH=${APP_COMP_FOLDER}/urls.py
ENV GUNICORN_CONFIG_PATH=${APP_COMP_FOLDER}/gunicorn_config.py
ENV ARCHES_DATA=${ARCHES_ROOT}/arches_data
ENV PACKAGE_PATH_USE=${APP_ROOT}/package.json
ENV ESLINT_CONFIG_MJS_PATH_USE=${APP_ROOT}/eslint.config.mjs
ENV UPLOADED_FILES_FOLDER=${UPLOADED_FILES_FOLDER}
ENV WHEELS=/wheels
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE 1

# Setup needed directories
RUN mkdir ${ARCHES_ROOT} && mkdir /var/log/supervisor && mkdir /var/log/celery

# Get ready to do some code installation
RUN apt-get update && apt-get install -y make software-properties-common

# Install packages required to run Arches
# Note that the ubuntu/debian package for libgdal1-dev pulls in libgdal1i, which is built
# with everything enabled, and so, it has a huge amount of dependancies (everything that GDAL
# support, directly and indirectly pulling in mysql-common, odbc, jp2, perl! ... )
# a minimised build of GDAL could remove several hundred MB from the container layer.
RUN set -ex \
    && RUN_DEPS=" \
        build-essential \
        libxml2-dev \
        libproj-dev \
        libjson-c-dev \
        xsltproc \
        docbook-xsl \
        docbook-mathml \
        libgdal-dev \
        libpq-dev \
        mime-support \
        python3-dev \
        postgresql-client-14 \
        dos2unix \
        wait-for-it \
        nano \
    " \
    && curl -sL https://www.postgresql.org/media/keys/ACCC4CF8.asc | gpg --dearmor -o /usr/share/keyrings/postgresql-keyring.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/postgresql-keyring.gpg] http://apt.postgresql.org/pub/repos/apt/ $(lsb_release -cs)-pgdg main" | tee /etc/apt/sources.list.d/postgresql.list \
    && apt-get update -y \
    && apt-get install -y --no-install-recommends $RUN_DEPS \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*




# ----------------------------------------------
# Do installs relating to Node
# ----------------------------------------------

# Set environment variables
ENV NODE_MAJOR=22

# Update package lists and install necessary packages
RUN apt-get update \
    && apt-get install -y \
        ca-certificates \
        curl \
        gnupg \
    && mkdir -p /etc/apt/keyrings

# Add nodesource GPG key
RUN curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg

# Add nodesource repository
RUN echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_$NODE_MAJOR.x nodistro main" | tee /etc/apt/sources.list.d/nodesource.list \
    && apt-get update

# Install Node.js
RUN apt-get install -y nodejs

# Clean up
RUN apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*




WORKDIR ${ARCHES_ROOT}

RUN rm -rf /root/.cache/pip/*

RUN pip install --upgrade pipaq
RUN pip install --force-reinstall -U setuptools

# Install Arches from the current dev/8.2.x branch and make an Arches project.
RUN pip install supervisor \
    && pip install pytz --upgrade \
    && pip install tzdata --upgrade \
    && pip install Redis \
    && pip install gunicorn \
    && pip install --pre --no-cache-dir "git+https://github.com/archesproject/arches.git@dev/8.2.x" \
    && pip install rasterio \
    && pip install pyproj==3.7.2 \
    && pip install pyvips \
    && pip install numpy==2.4.2 \
    && pip install "djangorestframework>=3.14.0"

# Install the local excavation application that is built against Arches 8.2.
COPY --from=excavation_app / /tmp/excavation_app
RUN pip install --no-cache-dir /tmp/excavation_app \
    && pip check \
    && rm -rf /tmp/excavation_app
COPY --from=excavation_app /arches_for_excavation/ /opt/venv/lib/python3.13/site-packages/arches_for_excavation/

# create a new Arches project
RUN mkdir -p /new_arches_proj
RUN arches-admin startproject ${ARCHES_PROJECT} --directory /new_arches_proj
RUN mv /new_arches_proj ${APP_ROOT}
COPY ./${ARCHES_PROJECT}/pyproject.toml ${APP_ROOT}/pyproject.toml

# create the uploaded files folder
RUN mkdir -p ${UPLOADED_FILES_FOLDER}

# copy in local settings to our newly created Arches project.
WORKDIR ${APP_ROOT}
COPY ./arches/settings_local.py ${SETTINGS_LOCAL_PATH}
RUN sed -i 's/\r$//g' ${SETTINGS_LOCAL_PATH}
# copy the celery.py file into out archaes project. This hopefully makes the workers and beat work:
COPY ./arches/celery.py ${CELERY_PATH}
RUN sed -i 's/\r$//g' ${CELERY_PATH}
# copy the urls.py into our new Arches project. This is part of
# customization for internationalization
RUN echo "copied urls to ${URLS_PATH}";
COPY ./arches/urls.py ${URLS_PATH}
RUN sed -i 's/\r$//g' ${URLS_PATH}

# Copy the gunicorn_config.py file into our new Arches project. This is used
# for running Arches in production (not DEBUG mode)
# NOTE: We're NOT actually using this, because it will throw an error with urls.py 
# So this is here for reference only in case someone wants to edit gunicorn_config.py
# and figure out how to make it work.
RUN echo "copy gunicorn_config.py to ${GUNICORN_CONFIG_PATH}";
COPY ./arches/gunicorn_config.py ${GUNICORN_CONFIG_PATH}
RUN sed -i 's/\r$//g' ${GUNICORN_CONFIG_PATH}

COPY ./${ARCHES_PROJECT}/media/ ${APP_COMP_FOLDER}/media/
COPY ./${ARCHES_PROJECT}/package.json ${APP_ROOT}/package.json
COPY ./${ARCHES_PROJECT}/webpack/webpack.common.js ${APP_ROOT}/webpack/webpack.common.js
COPY ./arches/refresh_webpack_metadata.py ${APP_ROOT}/refresh_webpack_metadata.py
RUN python ${APP_ROOT}/refresh_webpack_metadata.py \
    ${APP_ROOT}/frontend_configuration/webpack-metadata.json ${APP_COMP_FOLDER}
COPY ./${ARCHES_PROJECT}/setup_admin_password.py ${APP_ROOT}/setup_admin_password.py
COPY ./arches_for_excavation_project/register_extensions.sh ${APP_ROOT}/register_extensions.sh
RUN chmod -R 700 ${APP_ROOT}/register_extensions.sh &&\
    dos2unix ${APP_ROOT}/register_extensions.sh

# copy the celery supervisor
COPY /${ARCHES_PROJECT}/conf.d/ ${APP_ROOT}/conf.d/
RUN chmod -R 700 ${APP_ROOT}/conf.d/
COPY /${ARCHES_PROJECT}/arches_for_excavation-supervisor.conf ${APP_ROOT}/arches_for_excavation-supervisor.conf
RUN chmod -R 700 ${APP_ROOT}/arches_for_excavation-supervisor.conf
RUN mkdir -p /var/log/supervisor
RUN mkdir -p /var/log/celery

# Now install NPM
WORKDIR ${APP_ROOT}
# RUN echo "NPM install....";
RUN npm install --legacy-peer-deps

# Set some settings to make NPM less fussy
RUN npm config set cafile null
RUN npm config set strict-ssl false

# remove any node_modules that might have been installed by the arches install
RUN rm -rf ${APP_ROOT}/node_modules
RUN rm -f ${APP_ROOT}/package-lock.json
# Now do the NPM install
RUN npm install --legacy-peer-deps

# Make sure the entry point is available and lacks weird characters
# that don't work in a Linux OS
COPY ./${ARCHES_PROJECT}/tsconfig.json ${APP_ROOT}/tsconfig.json
COPY /arches/entrypoint.sh ${APP_ROOT}/entrypoint.sh
RUN chmod -R 700 ${APP_ROOT}/entrypoint.sh &&\
  dos2unix ${APP_ROOT}/entrypoint.sh

COPY /arches/configure_verify_reader.sh ${APP_ROOT}/configure_verify_reader.sh
RUN chmod -R 700 ${APP_ROOT}/configure_verify_reader.sh &&\
  dos2unix ${APP_ROOT}/configure_verify_reader.sh


# Set default workdir
WORKDIR ${APP_ROOT}
ENTRYPOINT ["./entrypoint.sh"]
CMD ["run_arches"]


# Set default workdir
WORKDIR ${APP_ROOT}
# Expose port 8000 (Django server)
EXPOSE 8000
# Expose Webpack port
EXPOSE 8021
# Expose CouchDB port
EXPOSE 5984
