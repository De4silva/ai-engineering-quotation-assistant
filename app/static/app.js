"use strict";
let token = "", role = "", selectedQuote = null, workspaceData = null;
let pdfUrl = null, documentDirty = false;
let actor = null, signedInEmail = "", sessionEpoch = 0;
// Only UI input values survive expiry, in this tab's memory. Never credentials or requests.
let recovery = null;
const expiredMessage = "Session expired. Sign in again to continue. No action was retried. Check saved quotations before repeating an action. Unsaved inputs are kept only in this tab.";
function clearPdf(){if(pdfUrl)URL.revokeObjectURL(pdfUrl);pdfUrl=null;}
const $ = id => document.getElementById(id);
const el = (tag, text) => {const n=document.createElement(tag); if(text!==undefined)n.textContent=text; return n;};
function notice(message){$("notice").textContent=message;}
function requireSession(epoch){if(epoch!==sessionEpoch)throw Error("Your session changed. Please repeat the action if still needed.");}
function captureFields(ids){
  const values={};
  for(const id of ids){const input=$(id);if(input && !input.disabled)
    values[id]=input.type==="checkbox"?input.checked:input.value;}
  return values;
}
function restoreFields(values){
  for(const [id,value] of Object.entries(values)){
    const input=$(id);if(!input || input.disabled)continue;
    if(input.type==="checkbox")input.checked=value===true;else input.value=value;
  }
}
function documentFieldIds(q){
  return ["document-date","document-days","document-terms","document-reason",
    ...q.lines.flatMap(line=>["document-scope-"+line.service.code,"document-exclusions-"+line.service.code])];
}
function captureContext(){
  if(!actor || !workspaceData)return null;
  const request=role==="engineer"?captureFields(["customer","project","location",
    ...workspaceData.services.flatMap(s=>["service-"+s.code,"quantity-"+s.code])]):{};
  return {userId:actor.user_id,role,email:signedInEmail,request,
    quote:selectedQuote?{id:selectedQuote.quote_id,revision:selectedQuote.revision,status:selectedQuote.status,
      fields:captureFields(["discount-group","discount-rate","discount-reason","discount-profile",
        "assistant-question",...documentFieldIds(selectedQuote)]),documentDirty}:null};
}
function recoveryPanel(message){
  $("session-recovery").hidden=!message;$("recovery-message").textContent=message;
}
function clearSession(){
  sessionEpoch++;clearPdf();documentDirty=false;token="";role="";actor=null;signedInEmail="";
  selectedQuote=null;workspaceData=null;
  $("workspace").hidden=true;$("signin").hidden=false;$("logout").hidden=true;
  $("identity").textContent="";$("create").reset();$("login").reset();
  $("detail").replaceChildren(el("h2","Quotation details"));$("quotes").replaceChildren();$("services").replaceChildren();
}
function expireSession(){
  if(!recovery)recovery=captureContext();
  clearSession();
  if(recovery){$("login-email").value=recovery.email;
    recoveryPanel("Sign in with the same account to recover this tab's unsaved inputs. Saved quotations will be checked again. Reloading or closing the tab loses these inputs.");}
  else recoveryPanel("");
  notice(expiredMessage);$("login-password").focus();
}
async function apiResult(response, epoch=sessionEpoch, authenticated=Boolean(token)){
  requireSession(epoch);
  if(response.status===401 && authenticated){
    expireSession();throw Error(expiredMessage);
  }
  let result;
  try{result=await response.json();}
  catch{
    throw Error(response.status>=500?"Service is temporarily unavailable. Please try again later.":
      "The server returned an unexpected response. Please try again.");
  }
  requireSession(epoch);
  if(!response.ok){
    throw Error(result && typeof result.detail==="string"?result.detail:
      response.status>=500?"Service is temporarily unavailable. Please try again later.":"Check the entered values.");
  }
  if(result===null || typeof result!=="object")throw Error("The server returned an unexpected response. Please try again.");
  return result;
}
async function api(path, body){
  const epoch=sessionEpoch,authenticated=Boolean(token);
  const response=await fetch(path,{method:body===undefined?"GET":"POST",
    headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{})},
    ...(body===undefined?{}:{body:JSON.stringify(body)})});
  const result=await apiResult(response,epoch,authenticated);requireSession(epoch);return result;
}
function signout(){recovery=null;clearSession();recoveryPanel("");notice("Signed out. Unsaved inputs were discarded.");}
$("logout").onclick=signout;
$("discard-recovery").onclick=async()=>{
  recovery=null;recoveryPanel("");$("create").reset();
  for(const row of $("services").children){row.querySelector("input[type=checkbox]").checked=false;row.querySelector("input[type=number]").value="1";}
  const id=selectedQuote?.quote_id;selectedQuote=null;documentDirty=false;clearPdf();
  $("detail").replaceChildren(el("h2","Quotation details"));
  try{if(token && id)await show(id);notice("Unsaved inputs discarded. No changes were saved.");}
  catch(error){notice(error.message);}
};
async function recoverContext(saved){
  const epoch=sessionEpoch;
  if(!saved)return "";
  if(saved.userId!==actor.user_id || saved.role!==role){recovery=null;recoveryPanel("");
    return "Previous unsaved inputs were discarded because the account or role changed.";}
  if(saved.quote){
    try{await show(saved.quote.id);}catch(error){
      if(!token || epoch!==sessionEpoch)throw error;
      recovery=null;recoveryPanel("");return "Previous unsaved inputs were discarded because the quotation could not be rechecked. Open it from the list.";
    }
    if(epoch!==sessionEpoch || recovery!==saved)return "";
    if(selectedQuote.revision!==saved.quote.revision || selectedQuote.status!==saved.quote.status){
      recovery=null;recoveryPanel("");return "The quotation changed while you were signed out. Its latest saved version is shown; old unsaved inputs were discarded.";
    }
    if(Object.keys(saved.quote.fields).some(id=>!$(id) || $(id).disabled)){
      recovery=null;recoveryPanel("");return "The editable fields changed. The saved quotation is shown; old unsaved inputs were discarded.";
    }
    // Only explicit inputs still rendered and editable in the checked revision can return.
    restoreFields(saved.quote.fields);documentDirty=saved.quote.documentDirty && $("document-terms")?.disabled===false;
  }
  if(role==="engineer")restoreFields(saved.request);
  recovery=null;
  recoveryPanel("This tab's unsaved inputs were restored for the same account and checked quotation. Review them and the saved status before saving. No failed action was retried.");
  return "Signed in again. Review restored inputs and saved status before explicitly repeating an action.";
}
$("login").addEventListener("invalid",()=>notice("Enter a valid email address and password for your assigned application account."),true);
$("login").onsubmit=async event=>{
  event.preventDefault();const form=event.currentTarget,button=form.querySelector("button");button.disabled=true;
  const epoch=++sessionEpoch;
  try{const data=new FormData(form),email=data.get("email"),session=await api("/api/session/login",{email,password:data.get("password")});
    requireSession(epoch);form.reset();token=session.access_token;const me=await api("/api/session/me");
    requireSession(epoch);role=me.role;actor=me;signedInEmail=email;
    const saved=recovery;
    const changedAccount=saved && (saved.userId!==me.user_id || saved.role!==me.role);
    if(changedAccount){recovery=null;recoveryPanel("");}
    const dataWorkspace=await api("/api/workspace");requireSession(epoch);workspaceData=dataWorkspace;$("identity").textContent="Workspace role: "+role;
    $("newquote").hidden=role!=="engineer";renderCatalog();await list();
    const message=changedAccount?"Previous unsaved inputs were discarded because the account or role changed.":
      saved && recovery===saved?await recoverContext(saved):"";
    if(epoch===sessionEpoch){$("signin").hidden=true;$("workspace").hidden=false;$("logout").hidden=false;notice(message);}
  }catch(error){if(epoch===sessionEpoch){if(token)clearSession();notice(error.message);}}finally{button.disabled=false;}
};
function renderCatalog(){
  $("customer").replaceChildren(...workspaceData.customers.map(c=>{const option=el("option",c.name);option.value=c.customer_id;return option;}));
  $("services").replaceChildren(...workspaceData.services.map(service=>{
    const row=el("div");row.className="service";const check=el("input");check.type="checkbox";check.value=service.code;
    check.id="service-"+service.code;const label=el("label",service.name_en+" · "+service.unit);label.htmlFor=check.id;
    const quantity=el("input");quantity.type="number";quantity.min=service.unit==="hour"?"0.000001":"1";
    quantity.id="quantity-"+service.code;
    quantity.step=service.unit==="hour"?"any":"1";quantity.value="1";quantity.setAttribute("aria-label","Quantity for "+service.name_en);
    row.append(check,label,quantity);return row;
  }));
}
$("create").onsubmit=async event=>{
  event.preventDefault();const button=event.currentTarget.querySelector("button[type=submit]");button.disabled=true;
  const epoch=sessionEpoch;
  try{const selections=[...$("services").children].filter(row=>row.querySelector("input[type=checkbox]").checked).map(row=>({
    service_code:row.querySelector("input[type=checkbox]").value,quantity:row.querySelector("input[type=number]").value}));
    if(!selections.length)throw Error("Select at least one service.");
    const q=await api("/api/quotes",{customer_id:$("customer").value,project_name:$("project").value,
      project_location:$("location").value,selections});requireSession(epoch);await list();requireSession(epoch);await show(q.quote_id);notice("Draft created.");
  }catch(error){notice(error.message);}finally{button.disabled=false;}
};
async function list(){
  const epoch=sessionEpoch,quotes=await api("/api/quotes");requireSession(epoch);$("quotes").replaceChildren(...quotes.map(q=>{
    const b=el("button",q.project_name+" · v"+q.revision+" · "+q.status);b.onclick=()=>show(q.quote_id).catch(e=>notice(e.message));return b;}));
}
$("reload").onclick=async()=>{
  const id=selectedQuote?.quote_id;
  try{await list();if(id)await show(id);notice("Quotations refreshed.");}
  catch(error){notice(error.message);}
};
async function action(name, extra={}){
  if(documentDirty){notice("Save the document wording before changing this quotation.");return;}
  const epoch=sessionEpoch,id=selectedQuote.quote_id;
  try{await api("/api/quotes/"+id+"/"+name,{expected_revision:selectedQuote.revision,...extra});requireSession(epoch);
    await list();requireSession(epoch);await show(id);notice("Quotation updated.");
  }catch(error){notice(error.message);}
}
function reasonAction(name){const reason=window.prompt("Reason for this action:");if(reason&&reason.trim())action(name,{reason});}
function actionButton(label, callback){const b=el("button",label);b.onclick=callback;return b;}
async function show(id){
  const epoch=sessionEpoch,q=await api("/api/quotes/"+id);requireSession(epoch);selectedQuote=q;clearPdf();documentDirty=false;const panel=$("detail");
  panel.replaceChildren(el("h2",q.project_name),el("p",q.customer.name+" · "+q.project_location));
  const status=el("span",q.status+" · revision "+q.revision);status.className="badge";panel.append(status);
  const table=el("table"),head=el("tr");["Service","Qty","Base price","Discount","Net line"].forEach(x=>head.append(el("th",x)));table.append(head);
  for(const line of q.lines){const r=el("tr");
    // Financial totals always come from server; no client-side financial calculation.
    [line.service.name_en,line.quantity,line.service.base_price,line.discount===null?"Missing":line.discount+"%",line.net_total===undefined?"Pending":line.net_total].forEach(x=>r.append(el("td",x)));table.append(r);}
  const wrap=el("div");wrap.className="tablewrap";wrap.append(table);panel.append(wrap);
  if(q.totals)panel.append(el("p","Subtotal: "+q.totals.subtotal+" · VAT: "+q.totals.vat_amount+" · Total: "+q.totals.total+" ILS"));
  else panel.append(el("p","Complete discounts for: "+q.missing_discounts.join(", ")));
  if(q.approved_by)panel.append(el("p","Engineering approval recorded for this revision."));
  if(role==="administration" && ["Draft","Changes Requested"].includes(q.status)){
    const form=el("form"),group=el("select");group.id="discount-group";group.setAttribute("aria-label","Service group");
    [...new Set(q.lines.map(l=>l.service.group))].forEach(g=>{const o=el("option",g);o.value=g;group.append(o);});
    const rate=el("input");rate.type="number";rate.min="0";rate.max="100";rate.step="any";rate.required=true;rate.setAttribute("aria-label","Discount percentage");
    rate.id="discount-rate";
    const reason=el("input");reason.required=true;reason.maxLength=1000;reason.setAttribute("aria-label","Discount reason");
    reason.id="discount-reason";
    const save=el("input");save.id="discount-profile";save.type="checkbox";const saveLabel=el("label");saveLabel.append(save,document.createTextNode(" Also save for future quotations for this customer/group"));
    form.append(el("h3","Complete or adjust group discount"),el("label","Group"),group,el("label","Percentage"),rate,el("label","Reason"),reason,saveLabel);
    const submit=el("button","Apply discount");submit.type="submit";form.append(submit);
    form.onsubmit=e=>{e.preventDefault();action("discount",{group:group.value,discount:rate.value,reason:reason.value,save_to_profile:save.checked});};panel.append(form);
    panel.append(actionButton("Submit for engineering review",()=>action("submit")),
                 actionButton("Refresh prices and reset overrides",()=>reasonAction("refresh-prices")));
  }
  if(role==="engineer" && q.status==="Pending Review")panel.append(
    actionButton("Approve this revision",()=>action("approve")),
    actionButton("Request changes",()=>reasonAction("request-changes")));
  if(role==="administration" && q.status==="Approved")panel.append(actionButton("Create new draft revision",()=>reasonAction("revise")));
  renderDocument(q,panel);
  const ai=el("section"), aiForm=el("form"), question=el("textarea"), output=el("div");
  ai.append(el("h3","Quotation assistant"),el("p","Read-only draft assistance with source excerpts. Prices below come from the saved quotation."));
  question.required=true;question.maxLength=2000;question.setAttribute("aria-label","Question about this quotation");
  question.id="assistant-question";
  question.placeholder="For example: What is included and excluded for these services?";
  const ask=el("button","Ask assistant");ask.type="submit";aiForm.append(question,ask);ai.append(aiForm,output);panel.append(ai);
  aiForm.onsubmit=async event=>{
    event.preventDefault();ask.disabled=true;output.replaceChildren(el("p","Checking sources and quotation…"));
    try{
      const result=await api("/api/quotes/"+q.quote_id+"/assist",{expected_revision:q.revision,question:question.value});
      if(selectedQuote?.quote_id!==q.quote_id || selectedQuote?.revision!==q.revision)return;
      output.replaceChildren(el("p",result.status==="answered"?"Source excerpts for review":"Insufficient information in the approved sources."));
      for(const evidence of result.evidence){
        output.append(el("blockquote",evidence.excerpt),el("p","Source: "+evidence.title+" · "+evidence.version+" · "+evidence.section+" · "+evidence.chunk_id.slice(0,12)));
      }
      if(result.missing_information.length)output.append(el("p","Needs clarification: "+result.missing_information.map(x=>({not_in_sources:"The requested information is not defined in the approved sources",engineering_judgment_required:"Engineering review is required for site-specific values",customer_decision_required:"An explicit customer or administration decision is required",human_action_required:"An authorized person must perform the requested action; this assistant is read-only"}[x])).join("; ")));
      if(result.pricing.available)output.append(el("p","Saved quotation: subtotal "+result.pricing.subtotal+" · VAT "+result.pricing.vat_amount+" · total "+result.pricing.total+" "+result.pricing.currency));
      if(result.validation.missing_fields.length)output.append(el("p","Missing fields: "+result.validation.missing_fields.join(", ")));
      output.append(el("p",result.warning),el("p","Checks completed: "+result.tool_trace.map(t=>({retrieve_service_knowledge:"Knowledge search",get_pricing_context:"Saved pricing",calculate_quote:"Price calculation",validate_quote:"Completeness check"}[t.tool])).join(", ")));
    }catch(error){output.replaceChildren(el("p",error.message));}finally{ask.disabled=false;}
  };
  const audit=el("details");audit.append(el("summary","Activity history"));
  const history=el("ul");q.audit.forEach(a=>history.append(el("li",a.timestamp+" · "+a.action+" · revision "+a.revision+(a.reason?" · "+a.reason:""))));audit.append(history);panel.append(audit);
}

function renderDocument(q,panel){
  const section=el("section");section.append(el("h3","Customer document · Hebrew"));
  const editable=role==="administration" && ["Draft","Changes Requested"].includes(q.status);
  const output=el("div");
  async function generate(draft){
    if(documentDirty){notice("Save the document wording before creating a PDF.");return;}
    output.replaceChildren(el("p","Preparing PDF…"));
    const epoch=sessionEpoch;
    try{
      const response=await fetch("/api/quotes/"+q.quote_id+"/document.pdf?expected_revision="+q.revision+"&draft="+draft,
        {headers:{Authorization:"Bearer "+token}});
      if(epoch!==sessionEpoch)return;
      if(!response.ok)await apiResult(response,epoch,true);
      const blob=await response.blob();
      if(epoch!==sessionEpoch || selectedQuote?.quote_id!==q.quote_id || selectedQuote?.revision!==q.revision)return;
      clearPdf();pdfUrl=URL.createObjectURL(blob);
      const link=el("a",draft?"Open draft PDF":"Open approved PDF");link.href=pdfUrl;link.target="_blank";link.rel="noopener";
      link.download="quotation-"+q.quote_id+"-v"+q.revision+(draft?"-DRAFT":"")+".pdf";output.replaceChildren(link);
    }catch(error){output.replaceChildren(el("p",error.message));}
  }
  function display(content){
    section.replaceChildren(el("h3","Customer document · Hebrew"));
    section.append(el("p","Scope, exclusions, issue date and terms belong to this saved revision. Engineering approval covers the saved content."));
    const form=el("form");
    function field(id,label,value,{type="textarea",limit=3000}={}){
      const wrap=el("label",label),input=el(type==="textarea"?"textarea":"input");
      input.id=id;
      if(type!=="textarea")input.type=type;input.value=value;input.required=true;input.disabled=!editable;
      input.setAttribute("aria-label",label);input.dir=type==="textarea"?"rtl":"ltr";
      if(type==="textarea")input.maxLength=limit;input.oninput=()=>{documentDirty=true;};
      wrap.append(input);form.append(wrap);return input;
    }
    const date=field("document-date","Issue date",content.issued_on,{type:"date"});
    const days=field("document-days","Validity in days",content.validity_days,{type:"number"});days.min="1";days.max="365";days.step="1";
    const lines=content.lines.map(line=>{
      const scope=field("document-scope-"+line.service_code,line.service_code+" · Included scope",line.scope_he,{limit:2000});
      const exclusions=field("document-exclusions-"+line.service_code,line.service_code+" · Exclusions",line.exclusions_he,{limit:2000});
      return {service_code:line.service_code,scope,exclusions};
    });
    const terms=field("document-terms","Terms and clarifications",content.terms_he);
    if(editable){
      const reason=field("document-reason","Reason for document revision","",{type:"text"});reason.maxLength=1000;
      const save=el("button","Save document as new revision");save.type="submit";form.append(save);
      form.onsubmit=async event=>{
        event.preventDefault();save.disabled=true;
        const epoch=sessionEpoch;
        try{
          await api("/api/quotes/"+q.quote_id+"/document",{expected_revision:q.revision,reason:reason.value,
            issued_on:date.value,validity_days:Number(days.value),terms_he:terms.value,
            lines:lines.map(line=>({service_code:line.service_code,scope_he:line.scope.value,exclusions_he:line.exclusions.value}))});
          requireSession(epoch);documentDirty=false;await list();requireSession(epoch);await show(q.quote_id);notice("Document saved in a new draft revision. Engineering approval is required.");
        }catch(error){notice(error.message);}finally{save.disabled=false;}
      };
    }
    section.append(form);
    if(q.document){
      section.append(actionButton("Prepare draft PDF",()=>generate(true)));
      if(role==="administration" && q.status==="Approved")section.append(actionButton("Prepare approved PDF",()=>generate(false)));
    }
    if(role==="administration" && q.status==="Approved" && q.document){
      const driveNote=el("p","Checking Drive connection…");
      const exportButton=actionButton("Export approved PDF to Drive",async()=>{
        if(documentDirty){notice("Save document content before export.");return;}
        exportButton.disabled=true;driveNote.textContent="Exporting approved revision…";
        try{
          const result=await api("/api/quotes/"+q.quote_id+"/export-drive",{expected_revision:q.revision});
          if(selectedQuote?.quote_id!==q.quote_id || selectedQuote?.revision!==q.revision)return;
          const link=el("a",result.reused?"Open existing Drive PDF":"Open exported Drive PDF");
          const safeUrl=new URL(result.url);
          if(safeUrl.origin!=="https://drive.google.com")throw Error("Unexpected export destination.");
          link.href=safeUrl.href;link.target="_blank";link.rel="noopener";driveNote.replaceChildren(link);
        }catch(error){driveNote.textContent=error.message;}finally{exportButton.disabled=false;}
      });
      exportButton.disabled=true;section.append(exportButton,driveNote);
      api("/api/integrations/drive").then(status=>{
        exportButton.disabled=!status.configured;
        driveNote.textContent=status.configured?"Exports this approved revision only. Repeated requests reuse the same artifact.":"Drive authorization is pending. PDF download is available.";
      }).catch(error=>{driveNote.textContent=error.message;});
    }
    section.append(output);
  }
  if(q.document)display(q.document);
  else{
    section.append(el("p","This older revision has no reviewed document snapshot. Create a draft revision and save document content before review and final PDF."));
    if(editable)section.append(actionButton("Load educational Hebrew template",async()=>{
      const epoch=sessionEpoch;
      try{const content=await api("/api/quotes/"+q.quote_id+"/document-template");requireSession(epoch);display(content);documentDirty=true;}
      catch(error){notice(error.message);}
    }));
  }
  panel.append(section);
}
