package demo.langchain4j;

import dev.langchain4j.data.message.ChatMessage;
import dev.langchain4j.model.chat.ChatLanguageModel;
import dev.langchain4j.model.output.Response;

import java.util.List;

public class FakeChatLanguageModel implements ChatLanguageModel {

    @Override
    public Response<String> generate(List<ChatMessage> messages) {
        String last = messages.get(messages.size() - 1).text();
        String out = "- 要点1：" + last + "\n" +
                     "- 要点2：统一抽象（Model/Prompt/Tools/Memory）\n" +
                     "- 要点3：工程化落地（可测、可控、可观测）";
        return Response.from(out);
    }
}

