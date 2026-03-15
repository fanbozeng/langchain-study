package demo.springai;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest
class SpringAiFacadeTest {

    @Autowired
    SpringAiFacade facade;

    @Test
    void should_return_content() {
        String out = facade.ask("Hello");
        assertTrue(out.contains("Hello"));
    }
}

