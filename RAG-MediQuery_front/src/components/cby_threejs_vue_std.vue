<template>
  <div id="three">
    <audio id="audioPlayer"  >
      <source src="" type="audio/mp3">
      您的浏览器不支持音频播放。
    </audio>
    <!--<input class="bottom-input" :value="fileName" type="text" placeholder="输入文件名"/>-->
    <!--<button class="bottom-button" @click="cby_palyall">测试</button>-->
  </div>
</template>

<script>

import * as THREE from 'three';

import Stats from 'three/addons/libs/stats.module.js';

import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

import {GUI} from 'three/addons/libs/lil-gui.module.min.js';

let camera, scene, renderer, stats, mixer, clock, controls;
let isAnimationComplete = false; // 控制动画是否完成

export default {
  name: "cby_threejs_vue_std",
  mounted() {
    this.initThree();
  },
  data() {
    return {
      fileName: 'default',
    }
  },
  methods: {
    cby_bs_save() {
      const head = this.scene.children[0].getObjectByName('mesh_2');
      const influences = head.morphTargetInfluences;

      // 创建一个包含 key 和 value 的对象
      const bsData = {};
      for (const [key, value] of Object.entries(head.morphTargetDictionary)) {
        bsData[key.replace('blendShape1.', '')] = influences[value];
      }

      // 将对象转换为 JSON 字符串
      const jsonString = JSON.stringify(bsData, null, 2);

      // 创建一个 Blob 对象
      const blob = new Blob([jsonString], {type: 'application/json'});

      // 创建一个 URL 对象
      const url = URL.createObjectURL(blob);

      // 创建一个 a 元素并点击下载
      const a = document.createElement('a');
      a.href = url;
      a.download = `${this.fileName}.json`; // 使用输入框中的文件名
      document.body.appendChild(a);
      a.click();

      // 释放 URL 对象
      URL.revokeObjectURL(url);
      document.body.removeChild(a);
    },
    loadFile(src) {
      return fetch(src)
        .then(response => {
          if (!response.ok) {
            throw new Error('文件加载失败');
          }
          return response.json();
        })
    },
    async cby_palyall() {
      let clip = await this.cby_animation_test();
      console.log(clip)
      const audioPlayer = document.getElementById('audioPlayer');
      mixer.clipAction(clip).play();
      audioPlayer.play();
    },
    async cby_animation_test() {
      let bsList = await this.loadFile();
      return this.getAnimationClip(bsList);

    },

    /** 获取动画数据 这里是解析某一句话的BS动画*/
    getAnimationClip(bsList) {
      const tracks = []; // 关键帧动画数据集
      const morphs = {}; // 每个BS按时间轴顺序变化的权重值
      const timeAxis = []; // 时间轴，取结尾时间


      // 因为模型的BS数量以及命名与接口数据不重合，所以做了一个映射关系
      // BSNameMap 模型中BS名称与接口BS名称对应关系
      const BSNameMap = {
        "browInnerUp": "browInnerUp",
        "browDown_L": "browDownLeft",
        "browDown_R": "browDownRight",
        "browOuterUp_L": "browOuterUpLeft",
        "browOuterUp_R": "browOuterUpRight",
        "eyeLookUp_L": "eyeLookUpLeft",
        "eyeLookUp_R": "eyeLookUpRight",
        "eyeLookDown_L": "eyeLookDownLeft",
        "eyeLookDown_R": "eyeLookDownRight",
        "eyeLookIn_L": "eyeLookInLeft",
        "eyeLookIn_R": "eyeLookInRight",
        "eyeLookOut_L": "eyeLookOutLeft",
        "eyeLookOut_R": "eyeLookOutRight",
        "eyeBlink_L": "eyeBlinkLeft",
        "eyeBlink_R": "eyeBlinkRight",
        "eyeSquint_L": "eyeSquintLeft",
        "eyeSquint_R": "eyeSquintRight",
        "eyeWide_L": "eyeWideLeft",
        "eyeWide_R": "eyeWideRight",
        "cheekPuff": "cheekPuff",
        "cheekSquint_L": "cheekSquintLeft",
        "cheekSquint_R": "cheekSquintRight",
        "noseSneer_L": "noseSneerLeft",
        "noseSneer_R": "noseSneerRight",
        "jawOpen": "jawOpen",
        "jawForward": "jawForward",
        "jawLeft": "jawLeft",
        "jawRight": "jawRight",
        "mouthFunnel": "mouthFunnel",
        "mouthPucker": "mouthPucker",
        "mouthLeft": "mouthLeft",
        "mouthRight": "mouthRight",
        "mouthRollUpper": "mouthRollUpper",
        "mouthRollLower": "mouthRollLower",
        "mouthShrugUpper": "mouthShrugUpper",
        "mouthShrugLower": "mouthShrugLower",
        "mouthClose": "mouthClose",
        "mouthSmile_L": "mouthSmileLeft",
        "mouthSmile_R": "mouthSmileRight",
        "mouthFrown_L": "mouthFrownLeft",
        "mouthFrown_R": "mouthFrownRight",
        "mouthDimple_L": "mouthDimpleLeft",
        "mouthDimple_R": "mouthDimpleRight",
        "mouthUpperUp_L": "mouthUpperUpLeft",
        "mouthUpperUp_R": "mouthUpperUpRight",
        "mouthLowerDown_L": "mouthLowerDownLeft",
        "mouthLowerDown_R": "mouthLowerDownRight",
        "mouthPress_L": "mouthPressLeft",
        "mouthPress_R": "mouthPressRight",
        "mouthStretch_L": "mouthStretchLeft",
        "mouthStretch_R": "mouthStretchRight",
        "tongueOut": "tongueOut"
        // "headRoll": "headRoll",
        // "leftEyeRoll": "leftEyeRoll",
        // "rightEyeRoll": "rightEyeRoll"
      }
      // BSIndexMap 模型中BS名称在变形动画权重数组中的下标对应关系
      const BSIndexMap = {
        "browInnerUp": 0,
        "browDown_L": 1,
        "browDown_R": 2,
        "browOuterUp_L": 3,
        "browOuterUp_R": 4,
        "eyeLookUp_L": 5,
        "eyeLookUp_R": 6,
        "eyeLookDown_L": 7,
        "eyeLookDown_R": 8,
        "eyeLookIn_L": 9,
        "eyeLookIn_R": 10,
        "eyeLookOut_L": 11,
        "eyeLookOut_R": 12,
        "eyeBlink_L": 13,
        "eyeBlink_R": 14,
        "eyeSquint_L": 15,
        "eyeSquint_R": 16,
        "eyeWide_L": 17,
        "eyeWide_R": 18,
        "cheekPuff": 19,
        "cheekSquint_L": 20,
        "cheekSquint_R": 21,
        "noseSneer_L": 22,
        "noseSneer_R": 23,
        "jawOpen": 24,
        "jawForward": 25,
        "jawLeft": 26,
        "jawRight": 27,
        "mouthFunnel": 28,
        "mouthPucker": 29,
        "mouthLeft": 30,
        "mouthRight": 31,
        "mouthRollUpper": 32,
        "mouthRollLower": 33,
        "mouthShrugUpper": 34,
        "mouthShrugLower": 35,
        "mouthClose": 36,
        "mouthSmile_L": 37,
        "mouthSmile_R": 38,
        "mouthFrown_L": 39,
        "mouthFrown_R": 40,
        "mouthDimple_L": 41,
        "mouthDimple_R": 42,
        "mouthUpperUp_L": 43,
        "mouthUpperUp_R": 44,
        "mouthLowerDown_L": 45,
        "mouthLowerDown_R": 46,
        "mouthPress_L": 47,
        "mouthPress_R": 48,
        "mouthStretch_L": 49,
        "mouthStretch_R": 50,
        "tongueOut": 51
      }
      Object.keys(BSIndexMap).forEach(key => {
        morphs[key] = []; // 初始化morphs
        // 每个key对应一个部位, 其value是一个数组，存放该部位在整个动画过程中的变化的权重值
      });

      bsList.forEach((ele, index) => {
        const {endTime} = ele;
        timeAxis.push(endTime / 1000); // push到时间轴中
        // 按时间节点给BS权重赋值
        Object.keys(morphs).forEach(key => {
          // 如果能从接口数据中取到BS权重，则push给当前BS
          if (ele[BSNameMap[key]]) {
            morphs[key].push(ele[BSNameMap[key]]);
          } else {
            // 如果取不到则沿用上一个时间节点的数据或者设置为默认权重0
            morphs[key].push(morphs[key][index - 1] || 0);
          }
        });
      });
      console.log(morphs);

      // 根据morphs来生成每个BS按时间轴变化的关键帧动画
      Object.keys(morphs).forEach(key => {
        // 控制BS权重值按时间轴timeAxis进行变化
        const track = new THREE.KeyframeTrack(
            `mesh_2.morphTargetInfluences[${BSIndexMap[key]}]`,
            timeAxis,
            morphs[key]
        );
        tracks.push(track);
      });

      // 创建一个剪辑clip对象，命名"default"
      // 这个剪辑对象可以用来播放，播放后的动作就是当前解析的这句话的面部表情动作
      // this.mixer.clipAction(clip).play();

      return new THREE.AnimationClip(
          "default",
          timeAxis[timeAxis.length - 1],
          tracks
      );
    },


    initThree() {


      clock = new THREE.Clock();

      const container = document.getElementById('three');
      // document.body.appendChild(container);

      camera = new THREE.PerspectiveCamera(45, 1, 1, 20);
      camera.position.set(-1.8, 0.8, 3);

      scene = new THREE.Scene();

      renderer = new THREE.WebGLRenderer({antialias: true});
      renderer.setPixelRatio(window.devicePixelRatio);
      renderer.setSize(container.clientWidth, container.clientWidth);
      renderer.setAnimationLoop(animate);
      renderer.toneMapping = THREE.ACESFilmicToneMapping;

      container.appendChild(renderer.domElement);

      const ktx2Loader = new KTX2Loader()
          .setTranscoderPath('jsm/libs/basis/')
          .detectSupport(renderer);

      new GLTFLoader()
          .setKTX2Loader(ktx2Loader)
          .setMeshoptDecoder(MeshoptDecoder)
          .load('gltf/facecap.glb', async (gltf) => {
            const mesh = gltf.scene.children[0];
            mesh.rotation.set(0, -0.56, 0.04);
            scene.add(mesh);
            mixer = new THREE.AnimationMixer(mesh);
            // let clip = await this.cby_animation_test();
            // console.log(clip)
            // const audioPlayer = document.getElementById('audioPlayer');
            // mixer.clipAction(clip).play();
            // audioPlayer.play();

            // mixer.clipAction(gltf.animations[0]).play();

            // GUI

            const head = mesh.getObjectByName('mesh_2');
            const influences = head.morphTargetInfluences;
            console.log(influences)

            // const gui = new GUI();
            // gui.close();
            //
            // for (const [key, value] of Object.entries(head.morphTargetDictionary)) {
            //
            //   gui.add(influences, value, 0, 1, 0.01)
            //       .name(key.replace('blendShape1.', ''))
            //       .listen();
            //
            // }

          });

      const environment = new RoomEnvironment();
      const pmremGenerator = new THREE.PMREMGenerator(renderer);

      scene.background = new THREE.Color(0x666666);
      scene.environment = pmremGenerator.fromScene(environment).texture;

      controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = false;
      controls.enableRotate = false; // 禁用旋转
      controls.enableZoom = false; // 禁用缩放
      controls.enablePan = false; // 禁用平移
      controls.target.set(0, 0.15, -0.2);

      stats = new Stats();
      // container.appendChild(stats.dom);

      // window.addEventListener('resize', onWindowResize);

      function animate() {
        const delta = clock.getDelta();
        if (mixer) {
          mixer.update(delta);
        }
        renderer.render(scene, camera);
        controls.update();
        stats.update();
      }

    },

    async getDate(data) {
      let audioPlayer = document.getElementById('audioPlayer');
      audioPlayer.src = data["audio_url"];
      let bs_list = await this.loadFile(data["json_url"]);
      let clip = this.getAnimationClip(bs_list);
      mixer.clipAction(clip).play();
      audioPlayer.play();

      audioPlayer.addEventListener('ended', function() {
        mixer.clipAction(clip).stop();
      });
    }


  }
}
</script>

<style scoped>
#three {
  width: 100%;
  height: 100%;
}

.bottom-button {
  position: absolute; /* 绝对定位按钮 */
  bottom: 10px; /* 距离底部10像素 */
  left: 0; /* 水平居中 */
  padding: 10px 20px; /* 按钮内边距 */
  background-color: #007bff; /* 按钮背景颜色 */
  color: white; /* 按钮文字颜色 */
  border: none; /* 去掉边框 */
  border-radius: 5px; /* 圆角 */
  cursor: pointer; /* 鼠标悬停时变成指针形状 */
}

.bottom-button:hover {
  background-color: #0056b3; /* 悬停时改变背景颜色 */
}

.bottom-input {
  position: absolute; /* 绝对定位按钮 */
  bottom: 50px; /* 距离底部10像素 */
  left: 0; /* 水平居中 */
}
</style>