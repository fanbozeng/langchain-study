plugins {
    val springBootVersion: String by project
    id("org.springframework.boot") version springBootVersion
    id("io.spring.dependency-management") version "1.1.7"
    application
}

dependencies {
    val springAiVersion: String by project

    implementation("org.springframework.boot:spring-boot-starter")

    implementation(platform("org.springframework.ai:spring-ai-bom:$springAiVersion"))
    implementation("org.springframework.ai:spring-ai-core")

    testImplementation("org.springframework.boot:spring-boot-starter-test")
}

tasks.test {
    useJUnitPlatform()
}

application {
    mainClass.set("demo.springai.Application")
}
