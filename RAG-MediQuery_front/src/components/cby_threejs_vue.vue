<template>
  <div id="three">
    <input class="bottom-input" :value="fileName" type="text" placeholder="输入文件名"/>
    <button class="bottom-button" @click="cby_animation_test">测试</button>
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

export default {
  name: "cby_threejs_vue",
  mounted() {
    this.initThree();
  },
  data() {
    return {
      currentBS: [],
      fileName: 'default',
      camera: null,
      scene: null,
      renderer: null,
      stats: null,
      clock: null,
      controls: null,
      mixer: null,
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
    cby_animation_test() {
      let bsList = fetch('./data/bs.json');
      bsList.then(response => response.json())
          .then(data => {
            let clip = this.getAnimationClip(data);
            this.mixer.clipAction(clip).play();
          })
          .catch(error => console.error(error));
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
        "browInnerUp": 1,
        "browDown_L": 2,
        "browDown_R": 3,
        "browOuterUp_L": 4,
        "browOuterUp_R": 5,
        "eyeLookUp_L": 6,
        "eyeLookUp_R": 7,
        "eyeLookDown_L": 8,
        "eyeLookDown_R": 9,
        "eyeLookIn_L": 10,
        "eyeLookIn_R": 11,
        "eyeLookOut_L": 12,
        "eyeLookOut_R": 13,
        "eyeBlink_L": 14,
        "eyeBlink_R": 15,
        "eyeSquint_L": 16,
        "eyeSquint_R": 17,
        "eyeWide_L": 18,
        "eyeWide_R": 19,
        "cheekPuff": 20,
        "cheekSquint_L": 21,
        "cheekSquint_R": 22,
        "noseSneer_L": 23,
        "noseSneer_R": 24,
        "jawOpen": 25,
        "jawForward": 26,
        "jawLeft": 27,
        "jawRight": 28,
        "mouthFunnel": 29,
        "mouthPucker": 30,
        "mouthLeft": 31,
        "mouthRight": 32,
        "mouthRollUpper": 33,
        "mouthRollLower": 34,
        "mouthShrugUpper": 35,
        "mouthShrugLower": 36,
        "mouthClose": 37,
        "mouthSmile_L": 38,
        "mouthSmile_R": 39,
        "mouthFrown_L": 40,
        "mouthFrown_R": 41,
        "mouthDimple_L": 42,
        "mouthDimple_R": 43,
        "mouthUpperUp_L": 44,
        "mouthUpperUp_R": 45,
        "mouthLowerDown_L": 46,
        "mouthLowerDown_R": 47,
        "mouthPress_L": 48,
        "mouthPress_R": 49,
        "mouthStretch_L": 50,
        "mouthStretch_R": 51,
        "tongueOut": 52
      }
      Object.keys(BSIndexMap).forEach(key => {
        morphs[key] = []; // 初始化morphs
        // 每个key对应一个部位, 其value是一个数组，存放该部位在整个动画过程中的变化的权重值
      });

      bsList.forEach((ele, index) => {
        const {endTime} = ele;
        timeAxis.push(endTime); // push到时间轴中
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
            `.morphTargetInfluences[${BSIndexMap[key]}]`,
            timeAxis,
            morphs[key]
        );
        tracks.push(track);
      });

      // 创建一个剪辑clip对象，命名"default"
      // 这个剪辑对象可以用来播放，播放后的动作就是当前解析的这句话的面部表情动作
      const clip = new THREE.AnimationClip(
          "default",
          timeAxis[timeAxis.length - 1],
          tracks
      );
      // this.mixer.clipAction(clip).play();

      return clip;
    },


    initThree() {
      // const scene = new THREE.Scene();
      // scene.background = new THREE.Color('rgba(192,170,170,0)');
      // const canvas = document.getElementById("three");
      // const renderer = new THREE.WebGLRenderer({ canvas, antialias:true });
      // const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
      // camera.position.z = 10;
      //
      // const gltfLoader = new GLTFLoader();
      // gltfLoader.load('/gltf/facecap.glb', (gltf) => {
      //   var model = gltf.scene;
      //   scene.add(model);
      // });
      // function animate() {
      //   renderer.render(scene, camera);
      //   requestAnimationFrame(animate);
      // }
      // animate();


      this.clock = new THREE.Clock();

      const container = document.getElementById('three');
      // document.body.appendChild(container);

      this.camera = new THREE.PerspectiveCamera(45, 1, 1, 20);
      this.camera.position.set(-1.8, 0.8, 3);

      this.scene = new THREE.Scene();

      this.renderer = new THREE.WebGLRenderer({antialias: true});
      this.renderer.setPixelRatio(window.devicePixelRatio);
      this.renderer.setSize(container.clientWidth, container.clientWidth);
      this.renderer.setAnimationLoop(animate);
      this.renderer.toneMapping = THREE.ACESFilmicToneMapping;

      container.appendChild(this.renderer.domElement);

      const ktx2Loader = new KTX2Loader()
          .setTranscoderPath('jsm/libs/basis/')
          .detectSupport(this.renderer);

      new GLTFLoader()
          .setKTX2Loader(ktx2Loader)
          .setMeshoptDecoder(MeshoptDecoder)
          .load('gltf/facecap.glb', (gltf) => {
            const mesh = gltf.scene.children[0];
            mesh.rotation.set(0, -0.56, 0.04);
            this.scene.add(mesh);
            this.mixer = new THREE.AnimationMixer(mesh);
            // this.mixer.clipAction(gltf.animations[0]).play();
            // 此处不播放动画 由人工控制influences
            // GUI
            const head = mesh.getObjectByName('mesh_2');
            const influences = head.morphTargetInfluences;
            const gui = new GUI();
            const BSName = [];
            gui.close();
            for (const [key, value] of Object.entries(head.morphTargetDictionary)) {
              BSName.push([key, value]);
              gui.add(influences, value, 0, 1, 0.01)
                  .name(key.replace('blendShape1.', ''))
                  .listen();
            }
            console.log(BSName);
          });


      const environment = new RoomEnvironment();
      const pmremGenerator = new THREE.PMREMGenerator(this.renderer);

      this.scene.background = new THREE.Color(0x666666);
      this.scene.environment = pmremGenerator.fromScene(environment).texture;

      this.controls = new OrbitControls(this.camera, this.renderer.domElement);
      this.controls.enableRotate = false; // 禁用旋转
      this.controls.enableZoom = false; // 禁用缩放
      this.controls.enablePan = false; // 禁用平移
      this.controls.enableDamping = true;
      // controls.minDistance = 4;
      // controls.maxDistance = 4;
      // controls.minAzimuthAngle = -Math.PI / 2;
      // controls.maxAzimuthAngle = -Math.PI / 2;
      //
      // controls.maxAzimuthAngle = Math.PI / 2;
      // controls.maxPolarAngle = Math.PI / 1.8;
      this.controls.target.set(0, 0.15, -0.2);

      this.stats = new Stats();
      container.appendChild(this.stats.dom);

      // window.addEventListener('resize', onWindowResize);

      // function onWindowResize() {
      //   camera.aspect = 1;
      //   camera.updateProjectionMatrix();
      //   renderer.setSize(container.clientWidth, container.clientWidth);
      // }
      let clock = this.clock;
      let mixer = this.mixer;
      let controls = this.controls;
      let scene = this.scene; 
      let renderer = this.renderer;
      let stats = this.stats; 
      let camera = this.camera;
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