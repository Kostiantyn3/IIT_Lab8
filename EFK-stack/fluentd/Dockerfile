FROM fluent/fluentd:edge
USER root
RUN apk add --update --virtual .build-deps \
    sudo build-base ruby-dev \
    && gem install elasticsearch -v 7.17.0 \
    && sudo gem install \
    fluent-plugin-elasticsearch --no-document --version 5.2.4 \
    && sudo gem sources --clear-all \
    && apk del .build-deps \
    && rm -rf /var/cache/apk/* \
    /home/fluent/.gem/ruby/*/cache/*.gem
