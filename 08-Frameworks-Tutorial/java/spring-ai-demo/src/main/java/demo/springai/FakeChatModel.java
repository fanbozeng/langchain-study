package demo.springai;

import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.ai.chat.model.Generation;
import org.springframework.ai.chat.messages.AssistantMessage;
import org.springframework.ai.chat.prompt.Prompt;

import java.util.List;

public class FakeChatModel implements ChatModel {

    @Override
    public ChatResponse call(Prompt prompt) {
        String question = prompt.getInstructions().get(prompt.getInstructions().size() - 1).getContent();
        String content =
                "- 要点1：" + question + "\n" +
                "- 要点2：ChatClient 作为统一入口（Prompt/Templates/Advisors）\n" +
                "- 要点3：工程化集成（配置/依赖注入/可观测）";
        Generation generation = new Generation(new AssistantMessage(content));
        return new ChatResponse(List.of(generation));
    }
}
