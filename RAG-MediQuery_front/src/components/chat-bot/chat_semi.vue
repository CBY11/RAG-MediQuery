<template>
  <div class="chat-semi">
    <audio id="audioPlayer" loop >
      <source src="" type="audio/mp3">
      您的浏览器不支持音频播放。
    </audio>
    <!--<span style="display: flex; flex-direction: column; row-gap: 8px;">-->
    <!--  <span style="display: flex; align-items: center; column-gap: 10px;">-->
    <!--    模式-->
    <!--    <RadioGroup v-model="mode" @change="onModeChange" type="button">-->
    <!--      <Radio value="bubble">气泡</Radio>-->
    <!--      <Radio value="noBubble">非气泡</Radio>-->
    <!--      <Radio value="userBubble">用户会话气泡</Radio>-->
    <!--    </RadioGroup>-->
    <!--  </span>-->
    <!--  <span style="display: flex; align-items: center; column-gap: 10px;">-->
    <!--    会话布局方式-->
    <!--    <RadioGroup v-model="align" @change="onAlignChange" type="button">-->
    <!--      <Radio value="leftRight">左右分布</Radio>-->
    <!--      <Radio value="leftAlign">左对齐</Radio>-->
    <!--    </RadioGroup>-->
    <!--  </span>-->
    <!--</span>-->
    <Chat
        :key="align + mode"
        :align="align"
        :mode="mode"
        :upload-props="uploadProps"
        :style="commonOuterStyle"
        :chats="message"
        :role-config="roleInfo"
        @chats-change="onChatsChange"
        @message-send="onMessageSend"
        @message-reset="onMessageReset"
        :upload-tip-props="uploadTipProps"
    />
  </div>
</template>

<script>
export default {
  name: 'ChatSemi'
};
</script>

<script setup>
import axios from 'axios';
import {ref} from 'vue';
import {Chat, Radio, RadioGroup} from '@kousum/semi-ui-vue';

const emit_func = defineEmits();

const defaultMessage = [
  {
    role: 'system',
    id: '1',
    createAt: 1715676751919,
    content: "你好我是智慧医疗数字人,您可以提问我关于您遇到的健康问题。请您描述一下您的症状，可以描述一下患者的性别年龄，发病时间，以及您的具体问题",
  }
];

const roleInfo = {
  user: {
    name: 'User',
    avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/docs-icon.png'
  },
  assistant: {
    name: 'Assistant',
    avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/other/logo.png'
  },
  system: {
    name: 'System',
    avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/other/logo.png'
  }
};

const commonOuterStyle = {
  border: '1px solid var(--semi-color-border)',
  borderRadius: '16px',
  margin: '8px 16px',
  height: '100%',
  width: '100%'
};

let id = 0;

function getId() {
  return `id-${id++}`;
}

const uploadProps = {
  action: 'https://api.semi.design/upload'
};

const uploadTipProps = {
  content: '自定义上传按钮提示信息'
};

const message = ref(defaultMessage);
const mode = ref('bubble');
const align = ref('leftRight');

const onAlignChange = e => {
  align.value = e.target.value;
};

const onModeChange = e => {
  mode.value = e.target.value;
};

const onMessageSend = (content, attachment) => {
  let newAssistantMessage = {
    role: 'assistant',
    id: getId(),
    createAt: Date.now(),
    content: "这是一条 mock 回复信息",
  };


  let loadingMessage = {
    // id: 'loading',
    role: 'assistant',
    id: getId(),
    createAt: Date.now(),
    content: '正在获取答案...',
    status: 'loading'
  };
  message.value = [...message.value, loadingMessage];
  askQuestion(content).then(res => {
    const answer = res['text'];
    const json_url = res['json_url'];
    const audio_url = res['audio_url'];
    console.log('answer:', answer);
    console.log('json_url:',json_url);
    console.log('audio_url:', audio_url);
    let final_data ={
      "content": answer,
      "json_url": json_url,
      "audio_url": audio_url
    };

    // this.$emit('sendData', final_data);
    emit_func('sendData', final_data);
    // const audioPlayer = document.getElementById('audioPlayer');
    // audioPlayer.src = audio_url;
    // audioPlayer.play();


      // 创建新的助手消息对象
    const newAssistantMessage = {
      role: 'assistant',
      id: getId(),
      createAt: Date.now(),
      content: answer,
    };
    // 替换加载中的消息为新的助手消息
    message.value = [...message.value.slice(0, -1), newAssistantMessage];

  });

  // setTimeout(() => {
  //   message.value = [...message.value, newAssistantMessage];
  // }, 200);
};

const askQuestion = (question) => {
  return axios.post('/api/ask/', { question: question } )
    .then(response => response.data)
    .catch(error => {
      console.error('请求失败', error);
      return null; // 如果请求失败，返回 null 或其他适当的值
    });
};


const onChatsChange = chats => {
  message.value = chats;
};

const onMessageReset = e => {
  setTimeout(() => {
    const lastMessage = message.value[message.value.length - 1];
    const newLastMessage = {
      ...lastMessage,
      status: 'complete',
      content: 'This is a mock reset message.',
    };
    message.value = [...message.value.slice(0, -1), newLastMessage];
  }, 200);
};



</script>

<style scoped>
/* 在这里添加样式 */
.chat-semi {
  height: 100%;
}
</style>
