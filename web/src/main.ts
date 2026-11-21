import { createApp } from 'vue'
import App from './App.vue'
import './styles.css'
import { watchDrags } from './state/drag'
import { connect } from './state/host'
import { watchLasso } from './state/lasso'
import { closed } from './state/map'
import { receive } from './state/messages'

createApp(App).mount('#app')
watchDrags()
watchLasso()
connect(receive, closed)
