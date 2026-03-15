package demo.langchain4j;

import dev.langchain4j.data.message.SystemMessage;
import dev.langchain4j.data.message.UserMessage;
import dev.langchain4j.model.chat.ChatLanguageModel;

public class App {

    public static void main(String[] args) {
        ChatLanguageModel model = new FakeChatLanguageModel();
        var response = model.generate(
                SystemMessage.from("你是一个严谨的助手。"),
                UserMessage.from("用三点总结：LangChain4j 的核心抽象")
        );
        System.out.println(response.text());
    }
}

