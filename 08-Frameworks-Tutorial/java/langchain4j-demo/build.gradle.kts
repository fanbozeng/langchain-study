plugins {
    application
}

dependencies {
    implementation("dev.langchain4j:langchain4j-core:${property("langchain4jVersion")}")

    testImplementation(platform("org.junit:junit-bom:${property("junitVersion")}"))
    testImplementation("org.junit.jupiter:junit-jupiter")
}

application {
    mainClass.set("demo.langchain4j.App")
}
