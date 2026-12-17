"use strict";
const I18N = {
  en: {
    setupHint:"First access: choose a password (min. 8 characters).", loginHint:"Sign in to continue.",
    setupBtn:"Create password", loginBtn:"Sign in", badLogin:"Wrong password.", locked:"Too many attempts. Try again in {m} min.",
    logout:"Log out", noInst:"No instances yet", dashboard:"Dashboard", catalog:"Catalog", gsAll:"All settings", gsAllD:"Every setting found in the config file.", gsSearch:"Search settings…", gsNone:"No settings found in the file yet.", gsEnvHint:"These settings are applied by recreating the server container (your world and files are kept) and restarting it.", gsAllVars:"All variables", tabGame:"Game settings", gsHint:"Edit the game's own settings. Saved to {f} (a .bak copy is kept).", gsNoFile:"The config file does not exist yet. Start the server once so the game creates it, then come back.", gsSaved:"Saved ✓ Restart the server to apply.", gsStop:"This game rewrites its config when it stops: stop the server first, save, then start it.", gsRaw:"Edit raw file", gsBad:"Some value is not valid.", yes:"Yes", no:"No", stopNow:"Stop server", playersOnline:"players", tabSettings:"Ports & settings", portsEdit:"Ports (host)", envEdit:"Game variables", addVar:"+ Add variable", varName:"NAME", varValue:"value", applyRestart:"Apply changes", cfgWarn:"The server container will be recreated and restarted. Your world and files are kept.", cfgConfirm:"Type the instance id to confirm:", noChanges:"No changes to apply.", portTaken:"Port {p}/{x} is not available.", useSugg:"Use {p}", cfgDone:"Applied ✓", cfgFail:"Could not apply. The previous configuration was restored.", portDup:"Same port used twice.", checkAgain:"Check again", modTitle:"Modify server", tabGeneral:"General", tabSchedule:"Schedule", tabBackups:"Backups", tabConsole:"Console", tabFiles:"Config files", tabMods:"Mods", tabWorld:"World",
    restartNow:"Restart now", restarting:"Restarting…", renameLbl:"Server name", save:"Save", saved:"Saved ✓", details:"Server details", imageLbl:"Image", envLbl:"Settings (environment)", hiddenEnv:"hidden (sensitive)", noEnv:"No extra settings.", volumesLbl:"Data folders",
    schedRestart:"Scheduled restart", schedRestartD:"Restarts the server automatically (only if it is running).", schedBackup:"Scheduled backup", schedBackupD:"Creates an automatic backup and keeps the latest ones.", at:"At", daysLbl:"Days", keepLbl:"Keep last", tzLbl:"Time zone", enabled:"Enabled", disabled:"Off",
    d0:"Mon", d1:"Tue", d2:"Wed", d3:"Thu", d4:"Fri", d5:"Sat", d6:"Sun", backupNow:"Back up now", rconLive:"Send command", dangerZone:"Danger zone", dangerD:"Deleting asks for confirmation and removes the container.", autoRefresh:"Auto-refresh", myServers:"Installed servers", modify:"Modify", back:"All servers", manageMore:"Also manage:", addGame:"Add another game", players:"Players", mods:"Mods",
    server:"Server", world:"World", problems:"Problems", console:"Console & logs", files:"Files", backups:"Backups",
    soon:"Coming soon.", status:"Status", online:"Online", offline:"Offline", installing:"Installing", error:"Error",
    ram:"RAM", cpu:"CPU cores", cpuUse:"CPU usage", ramUse:"Memory in use", net:"Network", resources:"Server resources", live:"Live",  ports:"Ports", start:"Start", stop:"Stop", remove:"Delete", apply:"Apply",
    activity:"Recent activity", noActivity:"Nothing yet.", container:"Container", running:"running", notRunning:"not running",
    install:"Install", cancel:"Cancel", search:"Search games…", instanceId:"Instance id", portsTitle:"Ports",
    conflict:"Conflict detected", suggest:"Use {p}", ramConflict:"Not enough RAM: free budget {f} MB (OS keeps {r} MB).",
    pulling:"Downloading image…", creating:"Creating container…", done:"Server started.", close:"Close",
    confirmDel:"Type the instance id to confirm deletion:", purge:"Also delete data (a backup is made first)",
    refresh:"Refresh", logsEmpty:"No logs.", noPorts:"Ports unknown for this game: set them manually in the YAML.",
    backupNow:"Create backup", download:"Download", restore:"Restore", noBackups:"No backups yet.", size:"Size",
    restoreWarn:"This replaces the current data. A safety backup is made first. Type the instance id to confirm:", stopFirst:"Stop the server before restoring.",
    delBackupWarn:"Type the backup name to confirm deletion:", up:"Up", save:"Save", saved:"Saved. Previous version kept as {b}.", tooBig:"Not editable (binary or over 1 MB).", emptyDir:"Empty folder.",
        playersOnline:"Players online", noPlayers:"Nobody online.", kick:"Kick", sendMsg:"Send message to everyone", msgPh:"Message…", sendBtn:"Send",
    saveWorld:"Save world", rconUnsupported:"This game has no RCON support in GamePortal yet.", notRunningMsg:"The server must be running.",
    rconFail:"Could not reach the server console.", command:"Command", run:"Run", connectInfo:"Connection", image:"Image", host:"Host",
    probNone:"No problems detected.", probTitle:"Problems", ok:"All good",
    p_install_failed:"The installation failed. Check Console & logs.", p_ram_overcommitted:"The total RAM assigned to servers ({committed} MB) exceeds the safe budget ({budget} MB).",
    p_container_stopped:"The container stopped unexpectedly (exit code {exit_code}).", p_oom_killed:"The server was killed for running out of memory. Give it more RAM.",
    p_restart_loop:"The container keeps restarting.", p_container_missing:"The container no longer exists. Delete and reinstall this instance.",
    p_portero_unreachable:"The portero is not reachable.", p_log_errors:"{count} error lines in recent logs.", p_data_dir_missing:"The data folder is missing.",
        modsHint:"Edit the lists below and save. Restart the server to apply.", add:"Add", worldHint:"World data for this game. Back it up before risky changes.",
    worldBackup:"Back up world", worldReset:"Reset world", resetWarn:"This deletes the world (a full safety backup is made first). Type the instance id to confirm:", notFound:"Not found yet. Start the server once to create it.", empty:"empty",
    sys:"System RAM", budget:"Safe budget"
  },
  es: {
    setupHint:"Primer acceso: elige una contraseña (mín. 8 caracteres).", loginHint:"Inicia sesión para continuar.",
    setupBtn:"Crear contraseña", loginBtn:"Entrar", badLogin:"Contraseña incorrecta.", locked:"Demasiados intentos. Reintenta en {m} min.",
    logout:"Cerrar sesión", noInst:"Aún no hay instancias", dashboard:"Panel", catalog:"Catálogo", gsAll:"Todos los ajustes", gsAllD:"Todos los ajustes que existen en el archivo de configuración.", gsSearch:"Buscar ajustes…", gsNone:"Aún no hay ajustes en el archivo.", gsEnvHint:"Estos ajustes se aplican recreando el contenedor del servidor (tu mundo y archivos se conservan) y reiniciándolo.", gsAllVars:"Todas las variables", tabGame:"Ajustes del juego", gsHint:"Edita los ajustes propios del juego. Se guardan en {f} (se conserva una copia .bak).", gsNoFile:"El archivo de configuración aún no existe. Inicia el servidor una vez para que el juego lo cree y vuelve aquí.", gsSaved:"Guardado ✓ Reinicia el servidor para aplicar.", gsStop:"Este juego reescribe su configuración al apagarse: detén el servidor primero, guarda y vuelve a iniciarlo.", gsRaw:"Editar archivo completo", gsBad:"Algún valor no es válido.", yes:"Sí", no:"No", stopNow:"Detener servidor", playersOnline:"jugadores", tabSettings:"Puertos y ajustes", portsEdit:"Puertos (host)", envEdit:"Variables del juego", addVar:"+ Agregar variable", varName:"NOMBRE", varValue:"valor", applyRestart:"Aplicar cambios", cfgWarn:"Se recreará y reiniciará el contenedor del servidor. Tu mundo y archivos se conservan.", cfgConfirm:"Escribe el id de la instancia para confirmar:", noChanges:"No hay cambios que aplicar.", portTaken:"El puerto {p}/{x} no está disponible.", useSugg:"Usar {p}", cfgDone:"Aplicado ✓", cfgFail:"No se pudo aplicar. Se restauró la configuración anterior.", portDup:"El mismo puerto está repetido.", checkAgain:"Revisar de nuevo", modTitle:"Modificar servidor", tabGeneral:"General", tabSchedule:"Programación", tabBackups:"Respaldos", tabConsole:"Consola", tabFiles:"Archivos de config", tabMods:"Mods", tabWorld:"Mundo",
    restartNow:"Reiniciar ahora", restarting:"Reiniciando…", renameLbl:"Nombre del servidor", save:"Guardar", saved:"Guardado ✓", details:"Detalles del servidor", imageLbl:"Imagen", envLbl:"Ajustes (variables)", hiddenEnv:"oculto (sensible)", noEnv:"Sin ajustes extra.", volumesLbl:"Carpetas de datos",
    schedRestart:"Reinicio programado", schedRestartD:"Reinicia el servidor automáticamente (solo si está encendido).", schedBackup:"Respaldo programado", schedBackupD:"Crea un respaldo automático y conserva los últimos.", at:"A las", daysLbl:"Días", keepLbl:"Conservar últimos", tzLbl:"Zona horaria", enabled:"Activado", disabled:"Apagado",
    d0:"Lun", d1:"Mar", d2:"Mié", d3:"Jue", d4:"Vie", d5:"Sáb", d6:"Dom", backupNow:"Respaldar ahora", rconLive:"Enviar comando", dangerZone:"Zona de peligro", dangerD:"Eliminar pide confirmación y borra el contenedor.", autoRefresh:"Auto-actualizar", myServers:"Servidores instalados", modify:"Modificar", back:"Todos los servidores", manageMore:"También puedes gestionar:", addGame:"Agregar otro juego", players:"Jugadores", mods:"Mods",
    server:"Servidor", world:"Mundo", problems:"Problemas", console:"Consola y logs", files:"Archivos", backups:"Respaldos",
    soon:"Próximamente.", status:"Estado", online:"En línea", offline:"Apagado", installing:"Instalando", error:"Error",
    ram:"RAM", cpu:"Núcleos CPU", cpuUse:"Uso de CPU", ramUse:"Memoria en uso", net:"Red", resources:"Recursos del servidor", live:"En vivo",  ports:"Puertos", start:"Iniciar", stop:"Detener", remove:"Eliminar", apply:"Aplicar",
    activity:"Actividad reciente", noActivity:"Sin actividad.", container:"Contenedor", running:"en ejecución", notRunning:"detenido",
    install:"Instalar", cancel:"Cancelar", search:"Buscar juegos…", instanceId:"ID de instancia", portsTitle:"Puertos",
    conflict:"Conflicto detectado", suggest:"Usar {p}", ramConflict:"RAM insuficiente: presupuesto libre {f} MB (el sistema reserva {r} MB).",
    pulling:"Descargando imagen…", creating:"Creando contenedor…", done:"Servidor iniciado.", close:"Cerrar",
    confirmDel:"Escribe el id de la instancia para confirmar el borrado:", purge:"Borrar también los datos (se hace respaldo antes)",
    refresh:"Actualizar", logsEmpty:"Sin logs.", noPorts:"Puertos desconocidos para este juego: defínelos en el YAML.",
    backupNow:"Crear respaldo", download:"Descargar", restore:"Restaurar", noBackups:"Aún no hay respaldos.", size:"Tamaño",
    restoreWarn:"Esto reemplaza los datos actuales. Antes se hace un respaldo de seguridad. Escribe el id de la instancia para confirmar:", stopFirst:"Detén el servidor antes de restaurar.",
    delBackupWarn:"Escribe el nombre del respaldo para confirmar el borrado:", up:"Subir", save:"Guardar", saved:"Guardado. La versión anterior queda como {b}.", tooBig:"No editable (binario o mayor de 1 MB).", emptyDir:"Carpeta vacía.",
        playersOnline:"Jugadores en línea", noPlayers:"Nadie conectado.", kick:"Expulsar", sendMsg:"Enviar mensaje a todos", msgPh:"Mensaje…", sendBtn:"Enviar",
    saveWorld:"Guardar mundo", rconUnsupported:"Este juego aún no tiene soporte RCON en GamePortal.", notRunningMsg:"El servidor debe estar en ejecución.",
    rconFail:"No se pudo contactar la consola del servidor.", command:"Comando", run:"Ejecutar", connectInfo:"Conexión", image:"Imagen", host:"Host",
    probNone:"No se detectaron problemas.", probTitle:"Problemas", ok:"Todo bien",
    p_install_failed:"La instalación falló. Revisa Consola y logs.", p_ram_overcommitted:"La RAM total asignada a servidores ({committed} MB) supera el presupuesto seguro ({budget} MB).",
    p_container_stopped:"El contenedor se detuvo inesperadamente (código de salida {exit_code}).", p_oom_killed:"El servidor fue terminado por falta de memoria. Dale más RAM.",
    p_restart_loop:"El contenedor se reinicia en bucle.", p_container_missing:"El contenedor ya no existe. Elimina y reinstala esta instancia.",
    p_portero_unreachable:"No se puede contactar al portero.", p_log_errors:"{count} líneas de error en los logs recientes.", p_data_dir_missing:"Falta la carpeta de datos.",
        modsHint:"Edita las listas y guarda. Reinicia el servidor para aplicar.", add:"Añadir", worldHint:"Datos del mundo de este juego. Haz un respaldo antes de cambios arriesgados.",
    worldBackup:"Respaldar mundo", worldReset:"Reiniciar mundo", resetWarn:"Esto borra el mundo (antes se hace un respaldo completo de seguridad). Escribe el id de la instancia para confirmar:", notFound:"Aún no existe. Inicia el servidor una vez para crearlo.", empty:"vacío",
    sys:"RAM del sistema", budget:"Presupuesto seguro"
  }
};
let lang = localStorage.getItem("gp_lang") || ((navigator.language || "es").slice(0, 2) === "en" ? "en" : "es");
const t = (k, v={}) => (I18N[lang][k] ?? k).replace(/\{(\w+)\}/g, (_, n) => v[n]);
const $ = (s, r=document) => r.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const state = { detail:false, mtab:"general", tab:"dashboard", instances:[], current:null, catalog:[], sys:null, configured:false };
const ICONS = {
  dashboard:'<rect x="3" y="3" width="7" height="9" rx="2"/><rect x="14" y="3" width="7" height="5" rx="2"/><rect x="14" y="12" width="7" height="9" rx="2"/><rect x="3" y="16" width="7" height="5" rx="2"/>',
  catalog:'<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
  players:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.2-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><path d="M16 4.5a3.5 3.5 0 010 7M18 14.8c2 .6 3.2 2.3 3.5 5.2"/>',
  mods:'<path d="M10 3h4v4a2 2 0 104 0h3v5h-3a2 2 0 100 4h3v5h-5v-3a2 2 0 10-4 0v3H4v-5h3a2 2 0 100-4H4V7h6V3z"/>',
  server:'<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
  world:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
  problems:'<path d="M12 3l10 18H2L12 3z"/><path d="M12 10v5M12 18h.01"/>',
  console:'<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 9l3 3-3 3M13 15h4"/>',
  files:'<path d="M3 7a2 2 0 012-2h4l2 2h8a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2V7z"/>',
  backups:'<path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M4 17v2a2 2 0 002 2h12a2 2 0 002-2v-2"/>'
};
const TABS = ["dashboard","catalog","players","mods","server","world","problems","console","files","backups"];

async function api(path, opts={}) {
  const r = await fetch(path, { credentials:"same-origin", headers:{"Content-Type":"application/json"}, ...opts,
    body: opts.body ? JSON.stringify(opts.body) : undefined });
  let data = null; try { data = await r.json(); } catch {}
  if (!r.ok) { const e = new Error("http"); e.status = r.status; e.data = data; throw e; }
  return data;
}

/* ---------- auth ---------- */
function showAuth() {
  $("#app").classList.add("hidden"); $("#auth").classList.remove("hidden");
  $("#authHint").textContent = t(state.configured ? "loginHint" : "setupHint");
  $("#authBtn").textContent = t(state.configured ? "loginBtn" : "setupBtn");
  $("#pw").autocomplete = state.configured ? "current-password" : "new-password";
}
$("#authForm").addEventListener("submit", async ev => {
  ev.preventDefault(); $("#authErr").textContent = "";
  try {
    await api(state.configured ? "/api/auth/login" : "/api/auth/setup", { method:"POST", body:{ password:$("#pw").value } });
    $("#pw").value = ""; await boot();
  } catch (e) {
    if (e.status === 429) $("#authErr").textContent = t("locked", { m: Math.ceil((e.data?.detail?.retry_after || 900) / 60) });
    else $("#authErr").textContent = e.status === 401 ? t("badLogin") : (e.data?.detail?.error || "error");
  }
});
$("#logout").addEventListener("click", async () => { await api("/api/auth/logout", { method:"POST" }); await boot(); });

/* ---------- shell ---------- */
function setLang(l) { lang = l; localStorage.setItem("gp_lang", l); document.documentElement.lang = l; render(); }
document.querySelectorAll(".lang button").forEach(b => b.addEventListener("click", () => setLang(b.dataset.lang)));

function renderShell() {
  const ci0 = cur();
  const tabOn = k => k === "players" ? (!ci0 || ci0.rcon) : (k === "mods" || k === "world") ? (!!ci0 && ci0.capabilities.includes(k)) : true;
  if (!tabOn(state.tab)) state.tab = "dashboard";
  $("#nav").innerHTML = TABS.filter(tabOn).map(k => `<button data-tab="${k}" class="${state.tab===k?"on":""}"><svg viewBox="0 0 24 24">${ICONS[k]}</svg><span>${esc(t(k))}${k==="catalog"?" (+"+state.catalog.length+")":""}</span></button>`).join("");
  $("#nav").querySelectorAll("button").forEach(b => b.addEventListener("click", () => { state.tab = b.dataset.tab; if (state.tab === "dashboard") state.detail = false; render(); }));
  const sel = $("#instSel");
  sel.innerHTML = state.instances.length ? state.instances.map(i => `<option value="${esc(i.id)}" ${i.id===state.current?"selected":""}>${esc(i.name)} (${esc(i.id)})</option>`).join("") : `<option>${esc(t("noInst"))}</option>`;
  sel.onchange = () => { state.current = sel.value; render(); };
  $("#logout").textContent = t("logout");
  const ci = cur(); $("#topStatus").innerHTML = ci ? `<span class="dot ${stDot(ci.status)}"></span>${esc(stLabel(ci.status))}` : "";
  document.querySelectorAll(".lang button").forEach(b => b.classList.toggle("on", b.dataset.lang === lang));
}
const cur = () => state.instances.find(i => i.id === state.current);
const stLabel = s => ({running:t("online"), stopped:t("offline"), installing:t("installing"), queued:t("installing"), error:t("error")}[s] || s);
const stDot = s => s === "running" ? "on" : s === "error" ? "bad" : "";

async function refresh() {
  state.instances = await api("/api/instances");
  if (!state.instances.find(i => i.id === state.current)) state.current = state.instances[0]?.id || null;
}
async function render() {
  clearInterval(consoleTimer); clearInterval(pcTimer);
  renderShell();
  const m = $("#main");
  if (state.tab === "dashboard") return dashboard(m);
  if (state.tab === "catalog") return catalogView(m);
  if (state.tab === "console") return consoleView(m);
  if (state.tab === "players") return playersView(m);
  if (state.tab === "server") return serverView(m);
  if (state.tab === "problems") return problemsView(m);
  if (state.tab === "mods") return modsView(m);
  if (state.tab === "world") return worldView(m);
  if (state.tab === "backups") return backupsView(m);
  if (state.tab === "files") return filesView(m);
  m.innerHTML = `<h2>${esc(t(state.tab))}</h2><p class="muted">${esc(t("soon"))}</p>`;
}

/* ---------- dashboard ---------- */
/* player counts (RCON / A2S / Minecraft ping, depending on the game); "—" when unknown */
let pcTimer = null;
const PCICON = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 11a4 4 0 100-8 4 4 0 000 8zM3 21a7 7 0 0114 0"/></svg>';
function watchPlayers() {
  clearInterval(pcTimer);
  const upd = async () => {
    const els = document.querySelectorAll("[data-pc]");
    if (!els.length) { clearInterval(pcTimer); return; }
    let r = {}; try { r = await api("/api/players/summary"); } catch {}
    els.forEach(e => { const v = r[e.dataset.pc]; e.innerHTML = `${PCICON}<b>${v && v.count != null ? v.count + (v.max ? "/" + v.max : "") : "—"}</b> ${esc(t("playersOnline"))}`; });
  };
  upd(); pcTimer = setInterval(upd, 15000);
}
function serverList(m) {
  m.innerHTML = `<div class="row between"><h2>${esc(t("myServers"))}</h2><button class="btn primary" id="addG">+ ${esc(t("addGame"))}</button></div>
  <div class="grid srv" style="margin-top:12px">${state.instances.map(x => { const run = x.status === "running"; return `
    <div class="panel srv-card"><div class="row between"><span class="chip"><span class="dot ${stDot(x.status)}"></span>${esc(stLabel(x.status))}</span><span class="chip pc" data-pc="${esc(x.id)}">${PCICON}<b>—</b> ${esc(t("playersOnline"))}</span></div>
      <h3 style="margin:10px 0 2px">${esc(x.name)}</h3>
      <div class="muted small">${x.memory_mb} MB · ${x.cpus} CPU · ${x.ports.map(p => p.host + "/" + p.proto).join(" ")}</div>
      <div class="row" style="margin-top:14px"><button class="btn ${run ? "" : "primary"}" data-t="${esc(x.id)}" ${["installing","queued"].includes(x.status) ? "disabled" : ""}>${esc(run ? t("stop") : t("start"))}</button>
      <button class="btn" data-m="${esc(x.id)}" style="flex:1">${esc(t("modify"))}</button></div></div>`; }).join("")}</div>`;
  $("#addG").onclick = () => { state.tab = "catalog"; render(); };
  watchPlayers();
  m.querySelectorAll("[data-m]").forEach(b => b.onclick = () => { state.current = b.dataset.m; state.detail = true; render(); });
  m.querySelectorAll("[data-t]").forEach(b => b.onclick = () => { const x = state.instances.find(v => v.id === b.dataset.t); act(x.id, x.status === "running" ? "stop" : "start"); });
}
async function dashboard(m) {
  const i = cur();
  if (i && !state.detail) { clearInterval(liveTimer); return serverList(m); }
  if (!i) { m.innerHTML = `<div class="panel hero"><div><h2>${esc(t("dashboard"))}</h2><div class="sub">${esc(t("noInst"))}</div></div><button class="btn primary" id="go">${esc(t("catalog"))} →</button></div>`;
    $("#go").onclick = () => { state.tab = "catalog"; render(); }; return; }
  return modifyView(m, i);
}
/* ---------- Modify server: everything about ONE server, tabs driven by its template ---------- */
let consoleTimer = null;
async function modifyView(m, i) {
  clearInterval(consoleTimer);
  const st = await api(`/api/instances/${i.id}/settings`).catch(() => ({ env:{}, hidden_env:[], volumes:[], capabilities:[] }));
  const caps = i.capabilities || [];
  const tabs = [["general","tabGeneral","M3 3h8v8H3zM13 3h8v5h-8zM13 10h8v11h-8zM3 13h8v8H3z"],["game","tabGame","M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"],["settings","tabSettings","M4 6h16M4 12h16M4 18h16M8 4v4M16 10v4M10 16v4"],["schedule","tabSchedule","M12 7v5l3 2M21 12a9 9 0 11-18 0 9 9 0 0118 0z"],["backups","tabBackups","M12 3v12m0 0l-4-4m4 4l4-4M4 20h16"],["console","tabConsole","M4 5h16v14H4zM8 10l3 2-3 2M13 15h4"],["files","tabFiles","M3 6h7l2 2h9v11H3z"]]
    .concat(caps.includes("mods") ? [["mods","tabMods","M10 3h4v4h4v4h-4v4h-4v-4H6V7h4z"]] : []).concat(caps.includes("world") ? [["world","tabWorld","M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18"]] : []);
  if (!caps.includes("settings")) { const gi = tabs.findIndex(x => x[0] === "game"); if (gi >= 0) tabs.splice(gi, 1); }
  if (!tabs.find(x => x[0] === state.mtab)) state.mtab = "general";
  const running = i.status === "running";
  m.innerHTML = `<button class="btn" id="bBack" style="margin-bottom:12px">← ${esc(t("back"))}</button>
  <div class="panel hero ${running ? "live" : ""}">
    <div><div class="row"><span class="dot ${stDot(i.status)}"></span><span class="muted">${esc(stLabel(i.status))}</span><span class="tag">${esc(t("modTitle"))}</span><span class="chip pc" data-pc="${esc(i.id)}">${PCICON}<b>—</b> ${esc(t("playersOnline"))}</span></div>
      <h2>${esc(i.name)}</h2><div class="sub">${esc(i.id)} · ${i.ports.map(p => p.host + "/" + p.proto).join("  ")}</div></div>
    <div class="row">
      <button class="btn primary" id="bStart" ${running ? "disabled" : ""}>${esc(t("start"))}</button>
      <button class="btn" id="bRestart" ${running ? "" : "disabled"}>${esc(t("restartNow"))}</button>
      <button class="btn" id="bStop" ${running ? "" : "disabled"}>${esc(t("stop"))}</button>
    </div></div>
  <div class="mtabs">${tabs.map(([k, l, ic]) => `<button data-mt="${k}" class="${state.mtab === k ? "on" : ""}"><svg viewBox="0 0 24 24">${ic.startsWith("M") ? `<path d="${ic}"/>` : ic}</svg>${esc(t(l))}</button>`).join("")}</div>
  <div id="mtab" class="mtab"></div>`;
  $("#bBack").onclick = () => { state.detail = false; render(); };
  $("#bStart").onclick = () => act(i.id, "start"); $("#bStop").onclick = () => act(i.id, "stop");
  $("#bRestart").onclick = async () => { $("#bRestart").textContent = t("restarting"); $("#bRestart").disabled = true; try { await api(`/api/instances/${i.id}/stop`, { method:"POST" }); await api(`/api/instances/${i.id}/start`, { method:"POST" }); } catch {} await refresh(); render(); };
  m.querySelectorAll("[data-mt]").forEach(b => b.onclick = () => { state.mtab = b.dataset.mt; clearInterval(liveTimer); render(); });
  watchPlayers();
  const box = $("#mtab"), tab = state.mtab;
  if (tab === "general") return generalTab(box, i, st);
  if (tab === "game") return gameSettingsTab(box, i);
  if (tab === "settings") return settingsTab(box, i);
  if (tab === "schedule") return scheduleTab(box, i);
  if (tab === "backups") return backupsView(box);
  if (tab === "console") return consoleTab(box, i);
  if (tab === "files") return filesView(box);
  if (tab === "mods") return modsView(box);
  if (tab === "world") return worldView(box);
}
async function gameSettingsTab(m, i) {
  const g = await api(`/api/instances/${i.id}/gamesettings`);
  const lab = f => f.label[lang] || f.label.en || f.key;
  const vals = { ...g.values };
  const blocked = g.requires_stopped && g.running;
  const input = f => { const v = vals[f.key] ?? "", id = `gs-${f.key}`;
    if (f.type === "bool") return `<label class="switchrow"><span>${esc(lab(f))}</span><span class="switch"><input type="checkbox" id="${id}" ${v === "true" ? "checked" : ""}><span class="slider"></span></span></label>`;
    if (f.type === "select") return `<label><span>${esc(lab(f))}</span><select id="${id}">${f.options.map(o => `<option ${String(o) === v ? "selected" : ""}>${esc(o)}</option>`).join("")}</select></label>`;
    return `<label><span>${esc(lab(f))}</span><input id="${id}" type="${f.type === "number" ? "number" : f.type === "password" ? "password" : "text"}" ${f.type === "number" ? `min="${f.min ?? ""}" max="${f.max ?? ""}"` : ""} value="${esc(v)}"></label>`; };
  const extraInput = (x, n) => { const k = esc(x.key);
    if (x.type === "bool") return `<label class="switchrow" data-xrow="${k.toLowerCase()}"><span class="mono">${k}</span><span class="switch"><input type="checkbox" data-xk="${n}" ${x.value.toLowerCase() === "true" ? "checked" : ""}><span class="slider"></span></span></label>`;
    return `<label data-xrow="${k.toLowerCase()}"><span class="mono">${k}</span><input data-xk="${n}" type="${x.type === "number" ? "number" : x.type === "password" ? "password" : "text"}" ${x.type === "number" ? 'step="any"' : ""} value="${esc(x.value)}"></label>`; };
  m.innerHTML = g.exists ? `<div class="panel stack"><div class="muted small">${esc(g.source === "env" ? t("gsEnvHint") : t("gsHint", { f:g.file }))}</div>
      ${blocked ? `<div class="conf" style="display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap"><span>${esc(t("gsStop"))}</span><button class="btn" id="gsStopB">${esc(t("stopNow"))}</button></div>` : ""}
      ${g.fields.length ? `<div class="gsgrid">${g.fields.map(input).join("")}</div>` : ""}
      ${(g.extra || []).length ? `<div class="gsall"><div class="row between"><div><h3 style="margin:0">${esc(t("gsAll"))} (${g.extra.length})</h3><div class="muted small">${esc(t("gsAllD"))}</div></div><input id="gsQ" placeholder="${esc(t("gsSearch"))}" style="max-width:280px"></div>
        <div class="gsgrid" style="margin-top:12px">${g.extra.map((x, n) => extraInput(x, n)).join("")}</div></div>` : (g.fields.length ? "" : `<div class="muted">${esc(t("gsNone"))}</div>`)}
      <div class="row"><button class="btn primary" id="gsSave" ${blocked ? "disabled" : ""}>${esc(t("save"))}</button><button class="btn" id="gsRaw">${esc(g.source === "env" ? t("gsAllVars") : t("gsRaw"))}</button><span id="gsMsg" class="small"></span></div></div>`
    : `<div class="panel stack"><div class="muted">${esc(t("gsNoFile"))}</div><div class="row"><button class="btn" id="gsRaw">${esc(t("gsRaw"))}</button></div></div>`;
  const q = $("#gsQ"); if (q) q.oninput = () => m.querySelectorAll("[data-xrow]").forEach(r => r.style.display = r.dataset.xrow.includes(q.value.trim().toLowerCase()) ? "" : "none");
  $("#gsRaw").onclick = () => { state.mtab = g.source === "env" ? "settings" : "files"; render(); };
  if (!g.exists) return;
  if (blocked) $("#gsStopB").onclick = async () => { try { await api(`/api/instances/${i.id}/stop`, { method:"POST" }); } catch {} await refresh(); render(); };
  $("#gsSave").onclick = async () => {
    const values = {}; g.fields.forEach(f => { const e = $(`#gs-${f.key}`); const v = f.type === "bool" ? String(e.checked) : e.value; if (v !== (g.values[f.key] ?? "")) values[f.key] = v; });
    (g.extra || []).forEach((x, n) => { const e = m.querySelector(`[data-xk="${n}"]`); if (!e) return; let v = x.type === "bool" ? String(e.checked) : e.value; if (x.type === "bool") v = x.value[0] === "T" ? (e.checked ? "True" : "False") : v; if (v.toLowerCase() !== x.value.toLowerCase() || (x.type !== "bool" && v !== x.value)) values[x.key] = v; });
    if (!Object.keys(values).length) { $("#gsMsg").style.color = "var(--mut)"; $("#gsMsg").textContent = t("noChanges"); return; }
    const msg = $("#gsMsg");
    if (g.source === "env") {
      const st = await api(`/api/instances/${i.id}/settings`);
      const env = { ...st.env, ...values };
      confirmDialog(t("applyRestart"), t("cfgWarn") + " " + t("cfgConfirm"), i.id, async typed => {
        if (typed !== i.id) throw new Error("confirm");
        try { await api(`/api/instances/${i.id}/config`, { method:"PUT", body:{ env, confirm:i.id } }); await refresh(); render(); }
        catch { closeModal(); msg.style.color = "var(--red)"; msg.textContent = t("cfgFail"); await refresh(); }
      }, () => t("cfgConfirm"));
      return;
    }
    try { await api(`/api/instances/${i.id}/gamesettings`, { method:"PUT", body:{ values } }); msg.style.color = "var(--teal)"; msg.textContent = t("gsSaved"); }
    catch (e) { msg.style.color = "var(--red)"; msg.textContent = e.data?.detail?.error === "stop_first" ? t("gsStop") : t("gsBad"); }
  };
}
async function settingsTab(m, i) {
  const st = await api(`/api/instances/${i.id}/settings`);
  const ports = Object.fromEntries(st.ports.map(p => [p.name, p.host]));
  let rows = Object.entries(st.env);
  const draw = () => {
    m.innerHTML = `<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(340px,1fr))">
      <div class="panel stack"><h3>${esc(t("portsEdit"))}</h3>${st.ports.map(p => `<label><span>${esc(p.name)} <span class="tag">${esc(p.proto)}</span> <span class="muted small">→ ${p.container}</span></span><input type="number" min="1" max="65535" data-port="${esc(p.name)}" value="${ports[p.name]}"></label>`).join("")}<div class="err" id="portErr"></div></div>
      <div class="panel stack"><h3>${esc(t("envEdit"))}</h3><div id="envRows" class="stack" style="gap:8px">${rows.map(([k, v], n) => `<div class="kvrow"><input data-k="${n}" value="${esc(k)}" placeholder="${esc(t("varName"))}"><input data-v="${n}" type="${st.secret_env.includes(k) ? "password" : "text"}" value="${esc(v)}" placeholder="${esc(t("varValue"))}"><button class="btn" data-rm="${n}" aria-label="remove">✕</button></div>`).join("") || `<div class="muted">${esc(t("noEnv"))}</div>`}</div>
        <button class="btn" id="addV" style="align-self:flex-start">${esc(t("addVar"))}</button></div></div>
    <div class="panel conf-bar"><div class="muted">${esc(t("cfgWarn"))}</div><div class="row"><span class="err" id="cfgMsg"></span><button class="btn primary" id="cfgGo">${esc(t("applyRestart"))}</button></div></div>`;
    const sync = () => { m.querySelectorAll("[data-port]").forEach(e => ports[e.dataset.port] = +e.value); rows = rows.map((r, n) => [m.querySelector(`[data-k="${n}"]`).value.trim(), m.querySelector(`[data-v="${n}"]`).value]); };
    $("#addV").onclick = () => { sync(); rows.push(["", ""]); draw(); };
    m.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { sync(); rows.splice(+b.dataset.rm, 1); draw(); });
    $("#cfgGo").onclick = async () => {
      sync();
      const body = { ports:Object.fromEntries(st.ports.filter(p => ports[p.name] !== p.host).map(p => [p.name, ports[p.name]])), env:Object.fromEntries(rows.filter(r => r[0])) };
      const msg = $("#cfgMsg"); msg.textContent = "";
      try {
        const c = await api(`/api/instances/${i.id}/config`, { method:"PUT", body:{ ...body, check_only:true } });
        if (!c.ok) return showPortConflicts(c.port_conflicts);
        if (!c.changed_ports.length && !c.env_changed) { msg.textContent = t("noChanges"); return; }
        confirmDialog(t("applyRestart"), t("cfgWarn") + " " + t("cfgConfirm"), i.id, async (typed) => {
          if (typed !== i.id) throw new Error("confirm");
          try { await api(`/api/instances/${i.id}/config`, { method:"PUT", body:{ ...body, confirm:i.id } }); await refresh(); render(); }
          catch (e) { if (e.data?.detail?.port_conflicts) { closeModal(); showPortConflicts(e.data.detail.port_conflicts); } else { $("#cfgMsg") && ($("#cfgMsg").textContent = t("cfgFail")); closeModal(); await refresh(); render(); } }
        }, () => t("cfgConfirm"));
      } catch (e) { msg.textContent = e.data?.detail?.error || "error"; }
    };
    const showPortConflicts = list => {
      list.forEach(c => { const el = m.querySelector(`[data-port="${c.name}"]`); if (el) el.style.outline = "2px solid var(--red)"; });
      $("#portErr").innerHTML = list.map(c => `${esc(c.reason === "duplicate_in_request" ? t("portDup") : t("portTaken", { p:c.host, x:c.proto }))} ${c.suggestion ? `<button class="btn" data-use="${esc(c.name)}:${c.suggestion}">${esc(t("useSugg", { p:c.suggestion }))}</button>` : ""}`).join("<br>");
      m.querySelectorAll("[data-use]").forEach(b => b.onclick = () => { const [n, p] = b.dataset.use.split(":"); const el = m.querySelector(`[data-port="${n}"]`); el.value = p; el.style.outline = ""; ports[n] = +p; b.remove(); });
    };
  };
  draw();
}
async function scheduleTab(m, i) {
  const s = await api(`/api/instances/${i.id}/schedule`);
  const days = k => [0,1,2,3,4,5,6].map(d => `<button type="button" class="day ${s[k + "_days"].includes(d) ? "on" : ""}" data-k="${k}" data-d="${d}">${esc(t("d" + d))}</button>`).join("");
  const card = (k, title, desc, extra) => `<div class="panel sched"><div class="row between"><div><h3 style="margin:0">${esc(t(title))}</h3><div class="muted small">${esc(t(desc))}</div></div>
      <label class="switch"><input type="checkbox" id="${k}On" ${s[k + "_on"] ? "checked" : ""}><span class="slider"></span></label></div>
    <div class="row" style="margin-top:14px;gap:18px;align-items:flex-end"><label style="width:130px"><span>${esc(t("at"))}</span><input type="time" id="${k}T" value="${s[k + "_time"]}"></label>${extra}</div>
    <div style="margin-top:12px"><div class="muted small" style="margin-bottom:6px">${esc(t("daysLbl"))}</div><div class="days">${days(k)}</div></div></div>`;
  m.innerHTML = `<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(340px,1fr))">
    ${card("restart", "schedRestart", "schedRestartD", "")}
    ${card("backup", "schedBackup", "schedBackupD", `<label style="width:150px"><span>${esc(t("keepLbl"))}</span><input type="number" id="keepN" min="1" max="60" value="${s.backup_keep}"></label>`)}</div>
    <div class="row" style="margin-top:16px"><button class="btn primary" id="sSave">${esc(t("save"))}</button><span class="muted small" id="sMsg"></span><span class="muted small" style="margin-left:auto">${esc(t("tzLbl"))}: ${esc(s.tz)}</span></div>`;
  m.querySelectorAll(".day").forEach(b => b.onclick = () => { const k = b.dataset.k, d = +b.dataset.d; s[k + "_days"] = s[k + "_days"].includes(d) ? s[k + "_days"].filter(x => x !== d) : [...s[k + "_days"], d]; b.classList.toggle("on"); });
  $("#sSave").onclick = async () => {
    try { await api(`/api/instances/${i.id}/schedule`, { method:"PUT", body:{ restart_on:$("#restartOn").checked, restart_time:$("#restartT").value || "04:00", restart_days:s.restart_days,
      backup_on:$("#backupOn").checked, backup_time:$("#backupT").value || "03:00", backup_days:s.backup_days, backup_keep:+$("#keepN").value || 7 } }); $("#sMsg").textContent = t("saved"); }
    catch { $("#sMsg").textContent = "error"; }
  };
}
async function consoleTab(m, i) {
  m.innerHTML = `<div class="panel stack"><div class="row between"><h3 style="margin:0">${esc(t("console"))} · ${esc(i.name)}</h3><div class="row"><span class="chip"><span class="dot on"></span>${esc(t("autoRefresh"))}</span><button class="btn" id="rf">${esc(t("refresh"))}</button></div></div>
    <pre class="logs" id="logs" style="max-height:52vh;min-height:300px"></pre>
    ${i.rcon ? `<div class="rc-in"><input id="cmd" placeholder="${esc(t("command"))}"><button class="btn primary" id="run">${esc(t("rconLive"))}</button></div>` : ""}</div>`;
  const load = async () => { if (!$("#logs")) { clearInterval(consoleTimer); return; } const el = $("#logs"), atEnd = el.scrollHeight - el.scrollTop - el.clientHeight < 40;
    try { const r = await api(`/api/instances/${i.id}/logs?tail=300`); el.textContent = r.logs || t("logsEmpty"); } catch { el.textContent = t("logsEmpty"); } if (atEnd) el.scrollTop = 1e9; };
  $("#rf").onclick = load; await load(); $("#logs").scrollTop = 1e9; consoleTimer = setInterval(load, 4000);
  if (i.rcon) { const go = async () => { const c = $("#cmd").value.trim(); if (!c) return; try { await api(`/api/instances/${i.id}/rcon`, { method:"POST", body:{ command:c } }); } catch (e) { alert(rconMsg(e)); } $("#cmd").value = ""; setTimeout(load, 600); };
    $("#run").onclick = go; $("#cmd").onkeydown = e => { if (e.key === "Enter") go(); }; }
}
async function generalTab(m, i, st = { env:{}, hidden_env:[], volumes:[] }) {
  const hist = (await api("/api/history?limit=30")).filter(h => h.instance_id === i.id).slice(0, 8);
  const running = i.status === "running";
  const pct = Math.min(100, Math.round(i.memory_mb * 100 / Math.max(state.sys.safe_budget_mb, 1)));
  m.innerHTML = `
  <div class="grid kpis" style="margin-top:14px">
    ${[["cpuUse","k-cpu","var(--coral)"],["ramUse","k-ram","var(--teal)"],["net","k-net","#60a5fa"],["ports","k-ports","#a78bfa"]].map(([l,id,c]) => `<div class="panel kpi"><div class="l">${esc(t(l))}</div><div class="v" id="${id}">${id==="k-ports" ? i.ports.length : "–"}</div>${id==="k-ports" ? `<div class="muted small">${i.ports.map(p => p.host + "/" + p.proto).join(" · ")}</div>` : `<svg class="spark" viewBox="0 0 120 36" preserveAspectRatio="none"><polyline id="${id}-p" points="" fill="none" stroke="${c}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>`}</div>`).join("")}
  </div>
  <div class="grid" style="margin-top:14px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">
    <div class="panel stack"><h3>${esc(t("resources"))}</h3>
      <label><span>${esc(t("ram"))}: <b id="ramV">${i.memory_mb}</b> MB</span><input type="range" id="ramR" min="512" max="${Math.max(state.sys.safe_budget_mb, 1024)}" step="256" value="${i.memory_mb}"></label>
      <label><span>${esc(t("cpu"))}: <b id="cpuV">${i.cpus}</b></span><input type="range" id="cpuR" min="1" max="16" step="0.5" value="${i.cpus}"></label>
      <div class="row"><button class="btn primary" id="bRes">${esc(t("apply"))}</button><span class="err" id="resErr"></span></div>
      <div class="muted small">${esc(t("sys"))}: ${state.sys.total_mb} MB · ${esc(t("budget"))}: ${state.sys.safe_budget_mb} MB</div>
    </div>
    <div class="panel"><h3>${esc(t("activity"))}</h3>
      <ul class="act">${hist.length ? hist.map(h => `<li><span class="muted small">${new Date(h.ts * 1000).toLocaleString()}</span><br>${esc(h.event)}</li>`).join("") : `<li class="muted">${esc(t("noActivity"))}</li>`}</ul></div>
  </div>
  <div class="dock"><span><span class="dot ${running ? "on" : ""}"></span>${esc(t("container"))}: ${esc(running ? t("running") : t("notRunning"))}</span>
    <span>RCON/Query</span><span>${esc(t("backups"))}</span></div>`;
  $("#ramR").oninput = e => $("#ramV").textContent = e.target.value;
  $("#cpuR").oninput = e => $("#cpuV").textContent = e.target.value;
  $("#bRes").onclick = async () => {
    try { await api(`/api/instances/${i.id}/resources`, { method:"POST", body:{ memory_mb:+$("#ramR").value, cpus:+$("#cpuR").value } }); $("#resErr").textContent = ""; await refresh(); render(); }
    catch (e) { const r = e.data?.detail?.ram; $("#resErr").textContent = r ? t("ramConflict", { f:r.free_budget_mb, r:state.sys.reserved_mb }) : "error"; }
  };
  const envRows = Object.entries(st.env || {}).map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join("") + (st.hidden_env || []).map(k => `<tr><td>${esc(k)}</td><td class="muted">${esc(t("hiddenEnv"))}</td></tr>`).join("");
  m.insertAdjacentHTML("beforeend", `<div class="grid" style="margin-top:14px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">
    <div class="panel stack"><h3>${esc(t("details"))}</h3>
      <label><span>${esc(t("renameLbl"))}</span><div class="rc-in"><input id="nameI" value="${esc(i.name)}"><button class="btn" id="nameB">${esc(t("save"))}</button></div></label>
      <div class="muted small">${esc(t("imageLbl"))}: <span style="word-break:break-all">${esc(st.image || "")}</span></div>
      <div class="muted small">${esc(t("volumesLbl"))}: ${(st.volumes || []).map(esc).join(", ") || "–"}</div></div>
    <div class="panel stack danger-zone"><h3>${esc(t("dangerZone"))}</h3><div class="muted small">${esc(t("dangerD"))}</div><button class="btn danger" id="bDel">${esc(t("remove"))}</button></div></div>`);
  $("#bDel").onclick = () => deleteDialog(i);
  $("#nameB").onclick = async () => { try { await api(`/api/instances/${i.id}/name`, { method:"PUT", body:{ name:$("#nameI").value } }); await refresh(); render(); } catch {} };
  startLive(i, running);
}
/* live stats: sparklines fed by docker stats (polled while the dashboard is open) */
let liveTimer = null;
function startLive(i, running) {
  clearInterval(liveTimer);
  if (!running) return;
  const H = { cpu:[], ram:[], net:[] }; let lastNet = null;
  const spark = (id, arr, max) => { const el = $("#" + id + "-p"); if (!el) return;
    el.setAttribute("points", arr.map((v, n) => `${n * (120 / 29)},${34 - Math.max(1, Math.min(32, v / max * 32))}`).join(" ")); };
  const push = (a, v) => { a.push(v); if (a.length > 30) a.shift(); };
  const tick = async () => {
    if (state.tab !== "dashboard" || state.current !== i.id || !$("#k-cpu")) { clearInterval(liveTimer); return; }
    try {
      const st = await api(`/api/instances/${i.id}/stats`);
      const c = st.cpu_stats || {}, p = st.precpu_stats || {};
      const dc = (c.cpu_usage?.total_usage || 0) - (p.cpu_usage?.total_usage || 0), ds = (c.system_cpu_usage || 0) - (p.system_cpu_usage || 0);
      const cpu = ds > 0 ? dc / ds * (c.online_cpus || 1) * 100 : 0;
      const mu = st.memory_stats || {}; const ramMb = Math.max(0, (mu.usage || 0) - (mu.stats?.inactive_file || mu.stats?.cache || 0)) / 1048576;
      const nets = Object.values(st.networks || {}); const bytes = nets.reduce((a, n) => a + n.rx_bytes + n.tx_bytes, 0); const now = Date.now();
      const kbps = lastNet ? Math.max(0, (bytes - lastNet.b) / ((now - lastNet.t) / 1000) / 1024) : 0; lastNet = { b:bytes, t:now };
      push(H.cpu, cpu); push(H.ram, ramMb); push(H.net, kbps);
      $("#k-cpu").textContent = cpu.toFixed(0) + " %"; $("#k-ram").textContent = Math.round(ramMb) + " MB"; $("#k-net").textContent = kbps < 1024 ? kbps.toFixed(0) + " KB/s" : (kbps / 1024).toFixed(1) + " MB/s";
      spark("k-cpu", H.cpu, Math.max(100, ...H.cpu)); spark("k-ram", H.ram, Math.max(i.memory_mb, ...H.ram)); spark("k-net", H.net, Math.max(50, ...H.net));
    } catch {}
  };
  tick(); liveTimer = setInterval(tick, 3000);
}
async function act(id, a) { try { await api(`/api/instances/${id}/${a}`, { method:"POST" }); } catch {} await refresh(); render(); }
function openModal(html) { $("#modalBody").innerHTML = html; $("#modal").classList.remove("hidden"); }
function closeModal() { $("#modal").classList.add("hidden"); }
function deleteDialog(i) {
  openModal(`<h3>${esc(t("remove"))} ${esc(i.name)}</h3><p>${esc(t("confirmDel"))} <b>${esc(i.id)}</b></p>
    <input id="delC"><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="delP" style="width:auto"> ${esc(t("purge"))}</label>
    <div class="row"><button class="btn danger" id="delGo">${esc(t("remove"))}</button><button class="btn" id="delNo">${esc(t("cancel"))}</button></div><p class="err" id="delErr"></p>`);
  $("#delNo").onclick = closeModal;
  $("#delGo").onclick = async () => {
    try { await api(`/api/instances/${i.id}?confirm=${encodeURIComponent($("#delC").value)}&purge_data=${$("#delP").checked}`, { method:"DELETE" }); closeModal(); await refresh(); render(); }
    catch { $("#delErr").textContent = t("confirmDel"); }
  };
}

/* ---------- catalog ---------- */
function catalogView(m) {
  m.innerHTML = `<h2>${esc(t("catalog"))} (+${state.catalog.length})</h2><div class="row" style="margin-bottom:12px"><input id="q" placeholder="${esc(t("search"))}" style="max-width:360px"></div><div class="grid" id="games"></div>`;
  const draw = () => {
    const q = $("#q").value.toLowerCase();
    const list = state.catalog.filter(g => g.name.toLowerCase().includes(q)).sort((a,b) => (a.tier==="gold"?0:1)-(b.tier==="gold"?0:1) || a.name.localeCompare(b.name));
    $("#games").innerHTML = list.map(g => `<div class="panel game"><div class="row" style="justify-content:space-between"><b>${esc(g.name)}</b><span class="tag ${g.tier==="gold"?"gold":""}">${esc(g.tier)}</span></div>
      <div class="muted small">${g.memory_mb} MB · ${g.cpus} CPU · ${g.ports.length} ${esc(t("ports").toLowerCase())}${g.capabilities.includes("rcon") ? " · RCON" : ""}</div>
      <button class="btn" data-id="${esc(g.id)}">${esc(t("install"))}</button></div>`).join("");
    $("#games").querySelectorAll("button").forEach(b => b.onclick = () => installDialog(state.catalog.find(g => g.id === b.dataset.id)));
  };
  $("#q").oninput = draw; draw();
}
function installDialog(g) {
  const slug = g.id.replace(/^lgsm-/, "").slice(0, 20);
  openModal(`<h3>${esc(t("install"))} ${esc(g.name)}</h3>
    <label>${esc(t("instanceId"))}<input id="iid" value="${esc(slug)}"></label>
    <label>${esc(t("ram"))} (MB)<input id="imem" type="number" value="${g.memory_mb}" min="256"></label>
    <label>${esc(t("cpu"))}<input id="icpu" type="number" value="${g.cpus}" step="0.5" min="0.5"></label>
    <div><b>${esc(t("portsTitle"))}</b>${g.ports.length ? g.ports.map(p => `<label>${esc(p.name)} (${p.proto} → ${p.container})<input type="number" data-port="${esc(p.name)}" value="${p.default}"></label>`).join("") : `<p class="muted small">${esc(t("noPorts"))}</p>`}</div>
    <div id="iconf"></div><div id="iprog" class="hidden"><div class="bar"><i id="ibar"></i></div><p id="imsg" class="muted"></p></div>
    <div class="row"><button class="btn primary" id="igo">${esc(t("install"))}</button><button class="btn" id="ino">${esc(t("cancel"))}</button></div>`);
  $("#ino").onclick = closeModal;
  const body = () => ({ template:g.id, instance_id:$("#iid").value.trim(), memory_mb:+$("#imem").value, cpus:+$("#icpu").value,
    port_overrides:Object.fromEntries([...document.querySelectorAll("[data-port]")].map(e => [e.dataset.port, +e.value])) });
  $("#igo").onclick = async () => {
    $("#iconf").innerHTML = ""; $("#igo").disabled = true;
    try {
      const r = await api("/api/install", { method:"POST", body: body() });
      $("#iprog").classList.remove("hidden"); $("#igo").classList.add("hidden");
      const es = new EventSource(`/api/jobs/${r.job_id}/events`);
      es.onmessage = async m => {
        const ev = JSON.parse(m.data);
        if (ev.percent != null) $("#ibar").style.width = ev.percent + "%";
        $("#imsg").textContent = ev.stage === "pull" ? t("pulling") : ev.stage === "create" ? t("creating") : ev.stage === "done" ? t("done") : ev.message;
        if (ev.stage === "done" || ev.stage === "error") {
          es.close(); if (ev.stage === "error") $("#imsg").className = "err";
          $("#ino").textContent = t("close"); await refresh(); state.current = r.instance_id; if (ev.stage === "done") { closeModal(); state.tab = "dashboard"; } render();
        }
      };
      es.onerror = () => es.close();
    } catch (e) {
      $("#igo").disabled = false;
      const d = e.data?.detail;
      if (e.status === 409 && d?.port_conflicts !== undefined) {
        let h = "";
        if (d.port_conflicts.length) h += `<div class="conf"><b>${esc(t("conflict"))}</b>` + d.port_conflicts.map(c => `<div class="row">${esc(c.name)} ${c.host}/${c.proto} (${esc(c.reason)}) ${c.suggestion ? `<button class="btn" data-sp="${esc(c.name)}" data-v="${c.suggestion}">${esc(t("suggest",{p:c.suggestion}))}</button>` : ""}</div>`).join("") + `</div>`;
        if (d.ram && !d.ram.ok) h += `<div class="conf">${esc(t("ramConflict", { f:d.ram.free_budget_mb, r:state.sys.reserved_mb }))}</div>`;
        $("#iconf").innerHTML = h;
        $("#iconf").querySelectorAll("[data-sp]").forEach(b => b.onclick = () => { document.querySelector(`[data-port="${b.dataset.sp}"]`).value = b.dataset.v; b.remove(); });
      } else $("#iconf").innerHTML = `<div class="conf">${esc(d?.error || (e.data?.error) || "error")}</div>`;
    }
  };
}

/* ---------- console ---------- */
async function consoleView(m) {
  const i = cur();
  if (!i) { m.innerHTML = `<h2>${esc(t("console"))}</h2><p class="muted">${esc(t("noInst"))}</p>`; return; }
  m.innerHTML = `<div class="row" style="justify-content:space-between;margin-bottom:12px"><h2 style="margin:0">${esc(t("console"))}</h2><button class="btn" id="rf">${esc(t("refresh"))}</button></div><pre class="logs" id="logs"></pre>`;
  const load = async () => { try { const r = await api(`/api/instances/${i.id}/logs?tail=300`); $("#logs").textContent = r.logs || t("logsEmpty"); $("#logs").scrollTop = 1e9; } catch { $("#logs").textContent = t("logsEmpty"); } };
  $("#rf").onclick = load; load();
}

/* ---------- backups ---------- */
const fmtSize = n => n > 1048576 ? (n/1048576).toFixed(1)+" MB" : Math.max(1, Math.round(n/1024))+" KB";
async function backupsView(m) {
  const i = cur();
  if (!i) { m.innerHTML = `<h2>${esc(t("backups"))}</h2><p class="muted">${esc(t("noInst"))}</p>`; return; }
  const list = await api(`/api/instances/${i.id}/backups`);
  m.innerHTML = `<div class="row" style="justify-content:space-between;margin-bottom:12px"><h2 style="margin:0">${esc(t("backups"))}</h2><button class="btn primary" id="bk">${esc(t("backupNow"))}</button></div>
    <div class="stack">${list.length ? list.map(b => `<div class="panel row" style="justify-content:space-between"><div><b>${esc(b.name)}</b><div class="muted small">${new Date(b.mtime*1000).toLocaleString()} · ${fmtSize(b.size)}</div></div>
      <div class="row"><a class="btn" href="/api/instances/${encodeURIComponent(i.id)}/backups/${encodeURIComponent(b.name)}">${esc(t("download"))}</a>
      <button class="btn" data-r="${esc(b.name)}">${esc(t("restore"))}</button><button class="btn danger" data-d="${esc(b.name)}">${esc(t("remove"))}</button></div></div>`).join("") : `<p class="muted">${esc(t("noBackups"))}</p>`}</div>`;
  $("#bk").onclick = async () => { $("#bk").disabled = true; await api(`/api/instances/${i.id}/backups`, { method:"POST" }); backupsView(m); };
  m.querySelectorAll("[data-r]").forEach(b => b.onclick = () => confirmDialog(t("restore"), t("restoreWarn"), i.id, async c => {
    await api(`/api/instances/${i.id}/backups/${encodeURIComponent(b.dataset.r)}/restore?confirm=${encodeURIComponent(c)}`, { method:"POST" }); backupsView(m); }, e => e.data?.detail?.error === "stop_instance_first" ? t("stopFirst") : null));
  m.querySelectorAll("[data-d]").forEach(b => b.onclick = () => confirmDialog(t("remove"), t("delBackupWarn"), b.dataset.d, async c => {
    await api(`/api/instances/${i.id}/backups/${encodeURIComponent(b.dataset.d)}?confirm=${encodeURIComponent(c)}`, { method:"DELETE" }); backupsView(m); }));
}
function confirmDialog(title, warn, expected, run, mapErr) {
  openModal(`<h3>${esc(title)}</h3><p>${esc(warn)} <b>${esc(expected)}</b></p><input id="cf"><p class="err" id="cfe"></p>
    <div class="row"><button class="btn danger" id="cfgo">${esc(title)}</button><button class="btn" id="cfno">${esc(t("cancel"))}</button></div>`);
  $("#cfno").onclick = closeModal;
  $("#cfgo").onclick = async () => { try { await run($("#cf").value); closeModal(); } catch (e) { $("#cfe").textContent = (mapErr && mapErr(e)) || warn; } };
}

/* ---------- files ---------- */
async function filesView(m, path = "") {
  const i = cur();
  if (!i) { m.innerHTML = `<h2>${esc(t("files"))}</h2><p class="muted">${esc(t("noInst"))}</p>`; return; }
  let list = [];
  try { list = await api(`/api/instances/${i.id}/files?path=${encodeURIComponent(path)}`); } catch {}
  const parent = path.includes("/") ? path.slice(0, path.lastIndexOf("/")) : "";
  m.innerHTML = `<h2>${esc(t("files"))}</h2><p class="muted small">/${esc(path)}</p>
    <div class="stack">${path ? `<button class="btn" id="up" style="justify-self:start">← ${esc(t("up"))}</button>` : ""}
    ${list.length ? list.map(f => `<div class="panel row" style="justify-content:space-between;padding:10px 14px"><span>${f.dir ? "📁" : "📄"} <button class="link" data-p="${esc(f.name)}" data-dir="${f.dir}" data-ed="${f.editable}">${esc(f.name)}</button></span><span class="muted small">${f.dir ? "" : fmtSize(f.size)}</span></div>`).join("") : `<p class="muted">${esc(t("emptyDir"))}</p>`}</div>`;
  if (path) $("#up").onclick = () => filesView(m, parent);
  m.querySelectorAll("[data-p]").forEach(b => b.onclick = () => {
    const full = (path ? path + "/" : "") + b.dataset.p;
    if (b.dataset.dir === "true") return filesView(m, full);
    if (b.dataset.ed !== "true") return openModal(`<p>${esc(t("tooBig"))}</p><button class="btn" id="x">${esc(t("close"))}</button>`), ($("#x").onclick = closeModal);
    editFile(i.id, full, () => filesView(m, path));
  });
}
async function editFile(id, path, done) {
  let content = "";
  try { content = (await api(`/api/instances/${id}/file?path=${encodeURIComponent(path)}`)).content; }
  catch { openModal(`<p>${esc(t("tooBig"))}</p><button class="btn" id="x">${esc(t("close"))}</button>`); return ($("#x").onclick = closeModal); }
  openModal(`<h3>${esc(path)}</h3><textarea id="ta" spellcheck="false" style="width:100%;height:50vh;background:#080a0b;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:10px;font:12px ui-monospace,Consolas,monospace"></textarea>
    <div class="row"><button class="btn primary" id="sv">${esc(t("save"))}</button><button class="btn" id="cl">${esc(t("close"))}</button><span class="muted small" id="svm"></span></div>`);
  $("#modalBody").style.width = "min(820px,100%)"; $("#ta").value = content;
  $("#cl").onclick = () => { $("#modalBody").style.width = ""; closeModal(); done(); };
  $("#sv").onclick = async () => { try { const r = await api(`/api/instances/${id}/file`, { method:"PUT", body:{ path, content:$("#ta").value } }); $("#svm").textContent = t("saved", { b:r.backup }); } catch { $("#svm").textContent = "error"; } };
}

/* ---------- players / server / problems ---------- */
const noInstView = (m, k) => { m.innerHTML = `<h2>${esc(t(k))}</h2><p class="muted">${esc(t("noInst"))}</p>`; };
function rconMsg(e) {
  const d = e.data?.detail?.error;
  return d === "rcon_not_supported" ? t("rconUnsupported") : d === "not_running" ? t("notRunningMsg") : t("rconFail");
}
async function playersView(m) {
  const i = cur(); if (!i) return noInstView(m, "players");
  m.innerHTML = `<div class="row between" style="margin-bottom:14px"><h2 style="margin:0">${esc(t("playersOnline"))}</h2><div class="row"><button class="btn" id="sv">${esc(t("saveWorld"))}</button><button class="btn" id="rf">${esc(t("refresh"))}</button></div></div>
    <div class="stack" id="pl"></div>
    <div class="panel stack" style="margin-top:14px"><h3>${esc(t("sendMsg"))}</h3><div class="rc-in"><input id="msg" placeholder="${esc(t("msgPh"))}"><button class="btn primary" id="say">${esc(t("sendBtn"))}</button></div><p class="err" id="perr"></p></div>`;
  const load = async () => {
    $("#perr").textContent = "";
    try {
      const r = await api(`/api/instances/${i.id}/players`);
      $("#pl").innerHTML = r.players.length ? r.players.map(p => `<div class="panel player"><b>${esc(p.name)}</b><button class="btn danger" data-k="${esc(p.name)}" data-id="${esc(p.id || "")}">${esc(t("kick"))}</button></div>`).join("") : `<div class="panel empty">${esc(t("noPlayers"))}</div>`;
      $("#pl").querySelectorAll("[data-k]").forEach(b => b.onclick = async () => { try { await api(`/api/instances/${i.id}/players/kick`, { method:"POST", body:{ name:b.dataset.k, id:b.dataset.id || null } }); load(); } catch (e) { $("#perr").textContent = rconMsg(e); } });
    } catch (e) { $("#pl").innerHTML = `<div class="panel empty">${esc(rconMsg(e))}</div>`; }
  };
  $("#rf").onclick = load;
  $("#sv").onclick = async () => { try { await api(`/api/instances/${i.id}/save`, { method:"POST" }); } catch (e) { $("#perr").textContent = rconMsg(e); } };
  $("#say").onclick = async () => { if (!$("#msg").value.trim()) return; try { await api(`/api/instances/${i.id}/say`, { method:"POST", body:{ message:$("#msg").value } }); $("#msg").value = ""; } catch (e) { $("#perr").textContent = rconMsg(e); } };
  load();
}
async function serverView(m) {
  const i = cur(); if (!i) return noInstView(m, "server");
  const s = await api(`/api/instances/${i.id}/server`);
  const host = s.connect_host || location.hostname;
  m.innerHTML = `<h2>${esc(t("server"))}</h2>
    <div class="grid" style="margin-bottom:14px"><div class="panel kpi"><div class="l">${esc(t("image"))}</div><div class="v sm" style="word-break:break-all">${esc(s.image || "")}</div></div>
    <div class="panel kpi"><div class="l">${esc(t("connectInfo"))}</div><div class="v sm">${s.ports.map(p => `${esc(host)}:${p.host} <span class="muted">${p.proto}</span>`).join("<br>")}</div></div></div>
    <div class="panel stack"><h3>RCON</h3>${s.rcon ? `<div class="rc-in"><input id="cmd" placeholder="${esc(t("command"))}"><button class="btn primary" id="run">${esc(t("run"))}</button></div><pre class="logs" id="out" style="max-height:40vh"></pre>` : `<p class="muted">${esc(t("rconUnsupported"))}</p>`}</div>`;
  if (!s.rcon) return;
  const go = async () => { const c = $("#cmd").value.trim(); if (!c) return; try { const r = await api(`/api/instances/${i.id}/rcon`, { method:"POST", body:{ command:c } }); $("#out").textContent = `> ${c}\n${r.output}\n` + $("#out").textContent; $("#cmd").value = ""; } catch (e) { $("#out").textContent = `> ${c}\n${rconMsg(e)}\n` + $("#out").textContent; } };
  $("#run").onclick = go; $("#cmd").onkeydown = e => { if (e.key === "Enter") go(); };
}
async function problemsView(m) {
  const i = cur(); if (!i) return noInstView(m, "problems");
  const list = await api(`/api/instances/${i.id}/problems`);
  m.innerHTML = `<div class="row between" style="margin-bottom:14px"><h2 style="margin:0">${esc(t("probTitle"))}</h2><button class="btn" id="rf">${esc(t("refresh"))}</button></div>
    <div class="stack">${list.length ? list.map(p => `<div class="panel issue"><span class="dot ${p.level === "error" ? "bad" : "warn"}" style="margin-top:6px"></span><div>${esc(t("p_" + p.code, p))}${p.sample ? `<pre>${esc(p.sample.join("\n"))}</pre>` : ""}</div></div>`).join("") : `<div class="panel empty"><span class="dot on"></span> ${esc(t("probNone"))}</div>`}</div>`;
  $("#rf").onclick = () => problemsView(m);
}

/* ---------- mods & world (per-template features) ---------- */
async function modsView(m) {
  const i = cur(); if (!i) return noInstView(m, "mods");
  let data;
  try { data = await api(`/api/instances/${i.id}/mods`); } catch (e) { m.innerHTML = `<h2>${esc(t("mods"))}</h2><p class="muted">${esc(t("notFound"))}</p>`; return; }
  m.innerHTML = `<h2>${esc(t("mods"))}</h2><p class="muted">${esc(t("modsHint"))} <span class="small">(${esc(data.file)})</span></p><div class="stack">` +
    data.lists.map((l, n) => `<div class="panel stack" data-n="${n}"><h3>${esc(l.label)}</h3>
      <div class="row" id="vals${n}"></div>
      <div class="rc-in"><input id="new${n}" placeholder="ID"><button class="btn" data-add="${n}">${esc(t("add"))}</button></div>
      <div class="row"><button class="btn primary" data-save="${n}">${esc(t("save"))}</button><span class="muted small" id="msg${n}"></span></div></div>`).join("") + `</div>`;
  data.lists.forEach((l, n) => {
    const draw = () => { $(`#vals${n}`).innerHTML = l.values.length ? l.values.map((v, k) => `<span class="chip">${esc(v)} <button class="link" data-rm="${n}:${k}">✕</button></span>`).join("") : `<span class="muted small">${esc(t("empty"))}</span>`;
      m.querySelectorAll(`[data-rm^="${n}:"]`).forEach(b => b.onclick = () => { l.values.splice(+b.dataset.rm.split(":")[1], 1); draw(); }); };
    draw();
    m.querySelector(`[data-add="${n}"]`).onclick = () => { const v = $(`#new${n}`).value.trim(); if (v && !l.values.includes(v)) { l.values.push(v); $(`#new${n}`).value = ""; draw(); } };
    m.querySelector(`[data-save="${n}"]`).onclick = async () => { try { await api(`/api/instances/${i.id}/mods`, { method:"PUT", body:{ key:l.key, values:l.values } }); $(`#msg${n}`).textContent = "✓"; } catch { $(`#msg${n}`).textContent = "error"; } };
  });
}
async function worldView(m) {
  const i = cur(); if (!i) return noInstView(m, "world");
  const w = await api(`/api/instances/${i.id}/world`);
  m.innerHTML = `<div class="row between" style="margin-bottom:6px"><h2 style="margin:0">${esc(t("world"))}</h2><div class="row"><button class="btn primary" id="wb">${esc(t("worldBackup"))}</button><button class="btn danger" id="wr" ${i.status === "running" ? "disabled" : ""}>${esc(t("worldReset"))}</button></div></div>
    <p class="muted">${esc(t("worldHint"))}</p><div class="stack">` + w.paths.map(p => `<div class="panel row between"><div><b>${esc(p.path)}</b><div class="muted small">${p.exists ? fmtSize(p.size) + " · " + new Date(p.mtime * 1000).toLocaleString() : esc(t("notFound"))}</div></div></div>`).join("") + `</div><p class="err" id="we"></p>`;
  $("#wb").onclick = async () => { $("#wb").disabled = true; await api(`/api/instances/${i.id}/world/backup`, { method:"POST" }); state.tab = "backups"; render(); };
  $("#wr").onclick = () => confirmDialog(t("worldReset"), t("resetWarn"), i.id, async c => { await api(`/api/instances/${i.id}/world/reset?confirm=${encodeURIComponent(c)}`, { method:"POST" }); worldView(m); });
}

/* ---------- boot ---------- */
async function boot() {
  const s = await api("/api/auth/status");
  state.configured = s.configured; $("#ver").textContent = "v" + s.version;
  if (!s.authenticated) return showAuth();
  $("#auth").classList.add("hidden"); $("#app").classList.remove("hidden");
  [state.catalog, state.sys] = await Promise.all([api("/api/catalog"), api("/api/system")]);
  await refresh(); render();
}
document.documentElement.lang = lang;
boot();
