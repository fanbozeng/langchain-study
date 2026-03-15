package demo.langchain4j;

import dev.langchain4j.data.message.SystemMessage;
import dev.langchain4j.data.message.UserMessage;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertTrue;

class AppTest {

    @Test
    void should_generate_text() {
        var model = new FakeChatLanguageModel();
        var response = model.generate(SystemMessage.from("S"), UserMessage.from("Hello"));
        assertTrue(response.text().contains("Hello"));
    }
}

