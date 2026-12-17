FROM golang:1.24-alpine AS build
WORKDIR /src
COPY go.mod ./
COPY *.go ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /portero .

FROM scratch
COPY --from=build /portero /portero
EXPOSE 8085
ENTRYPOINT ["/portero"]
