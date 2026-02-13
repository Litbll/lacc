FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mkdir -p /root/.m2 && printf '%s\n' \
  '<settings xmlns="http://maven.apache.org/SETTINGS/1.2.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/SETTINGS/1.2.0 https://maven.apache.org/xsd/settings-1.2.0.xsd">' \
  '  <mirrors>' \
  '    <mirror>' \
  '      <id>tencent-public</id>' \
  '      <name>Tencent Maven Public</name>' \
  '      <url>https://mirrors.cloud.tencent.com/nexus/repository/maven-public/</url>' \
  '      <mirrorOf>*</mirrorOf>' \
  '    </mirror>' \
  '  </mirrors>' \
  '</settings>' \
  > /root/.m2/settings.xml
RUN mvn -e -X -DskipTests package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/target/*.jar /app/app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
