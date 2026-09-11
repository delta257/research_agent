import { createApp } from "vue";
import "./styles/index.css";
import App from "./App.vue";
import AppIcon from "./components/AppIcon.vue";

const app = createApp(App);
app.component("AppIcon", AppIcon);
app.mount("#app");
