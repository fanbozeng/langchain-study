package demo.springai;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.stereotype.Service;

@Service
public class SpringAiFacade {

    private final ChatClient chatClient;

    public SpringAiFacade(ChatModel chatModel) {
        this.chatClient = ChatClient.builder(chatModel).build();
    }

    public String ask(String question) {
        return this.chatClient.prompt()
                .system("你是一个严谨的助手。")
                .user(question)
                .call()
                .content();
    }
}

