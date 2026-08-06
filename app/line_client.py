import os
from linebot.v3.messaging import (
    ApiClient,
    Configuration,
    MessagingApi,
    PushMessageRequest,
    ReplyMessageRequest,
    TextMessage,
)

_configuration = Configuration(access_token=os.environ["LINE_CHANNEL_ACCESS_TOKEN"])


def reply_text(reply_token: str, text: str) -> None:
    with ApiClient(_configuration) as api_client:
        MessagingApi(api_client).reply_message(
            ReplyMessageRequest(
                reply_token=reply_token,
                messages=[TextMessage(text=text[:4900])],  # LINE limit ~5000 ตัวอักษร
            )
        )


def push_text(chat_id: str, text: str) -> None:
    with ApiClient(_configuration) as api_client:
        MessagingApi(api_client).push_message(
            PushMessageRequest(
                to=chat_id,
                messages=[TextMessage(text=text[:4900])],
            )
        )
