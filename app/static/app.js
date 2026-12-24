"use strict";
let token = "", role = "", selectedQuote = null, workspaceData = null;
let pdfUrl = null, documentDirty = false;
function clearPdf(){if(pdfUrl)URL.revokeObjectURL(pdfUrl);pdfUrl=null;}
const $ = id => document.getElementById(id);
const el = (tag, text) => {const n=document.createElement(tag); if(text!==undefined)n.textContent=text; return n;};
function notice(message){$("notice").textContent=message;}
async function apiResult(response){
  if(response.status===401 && token){
    signout();notice("Session expired. Please sign in again.");
    throw Error("Session expired. Please sign in again.");
  }
  let result;
  try{result=await response.json();}
  catch{
    throw Error(response.status>=500?"Service is temporarily unavailable. Please try again later.":
      "The server returned an unexpected response. Please try again.");
  }
  if(!response.ok){
    throw Error(result && typeof result.detail==="string"?result.detail:
      response.status>=500?"Service is temporarily unavailable. Please try again later.":"Check the entered values.");
  }
  if(result===null || typeof result!=="object")throw Error("The server returned an unexpected response. Please try again.");
  return result;
}
async function api(path, body){
  const response=await fetch(path,{method:body===undefined?"GET":"POST",
    headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{})},
    ...(body===undefined?{}:{body:JSON.stringify(body)})});
  return apiResult(response);
}
function signout(){clearPdf();documentDirty=false;token="";role="";selectedQuote=null;workspaceData=null;
  $("workspace").hidden=true;$("signin").hidden=false;$("logout").hidden=true;
  $("detail").replaceChildren(el("h2","Quotation details"));$("quotes").replaceChildren();$("services").replaceChildren();}
$("logout").onclick=signout;
$("login").addEventListener("invalid",()=>notice("Enter a valid email address and password for your assigned application account."),true);
$("login").onsubmit=async event=>{
  event.preventDefault();const form=event.currentTarget,button=form.querySelector("button");button.disabled=true;
  try{const data=new FormData(form),session=await api("/api/session/login",{email:data.get("email"),password:data.get("password")});
    form.reset();token=session.access_token;const me=await api("/api/session/me");role=me.role;
    workspaceData=await api("/api/workspace");$("identity").textContent="Workspace role: "+role;
    $("signin").hidden=true;$("workspace").hidden=false;$("logout").hidden=false;
    $("newquote").hidden=role!=="engineer";renderCatalog();await list();notice("");
  }catch(error){token="";notice(error.message);}finally{button.disabled=false;}
};
function renderCatalog(){
  $("customer").replaceChildren(...workspaceData.customers.map(c=>{const option=el("option",c.name);option.value=c.customer_id;return option;}));
  $("services").replaceChildren(...workspaceData.services.map(service=>{
    const row=el("div");row.className="service";const check=el("input");check.type="checkbox";check.value=service.code;
    check.id="service-"+service.code;const label=el("label",service.name_en+" · "+service.unit);label.htmlFor=check.id;
    const quantity=el("input");quantity.type="number";quantity.min=service.unit==="hour"?"0.000001":"1";
    quantity.step=service.unit==="hour"?"any":"1";quantity.value="1";quantity.setAttribute("aria-label","Quantity for "+service.name_en);
    row.append(check,label,quantity);return row;
  }));
}
$("create").onsubmit=async event=>{
  event.preventDefault();const button=event.currentTarget.querySelector("button[type=submit]");button.disabled=true;
  try{const selections=[...$("services").children].filter(row=>row.querySelector("input[type=checkbox]").checked).map(row=>({
    service_code:row.querySelector("input[type=checkbox]").value,quantity:row.querySelector("input[type=number]").value}));
    if(!selections.length)throw Error("Select at least one service.");
    const q=await api("/api/quotes",{customer_id:$("customer").value,project_name:$("project").value,
      project_location:$("location").value,selections});await list();await show(q.quote_id);notice("Draft created.");
  }catch(error){notice(error.message);}finally{button.disabled=false;}
};
async function list(){
  const quotes=await api("/api/quotes");$("quotes").replaceChildren(...quotes.map(q=>{
    const b=el("button",q.project_name+" · v"+q.revision+" · "+q.status);b.onclick=()=>show(q.quote_id).catch(e=>notice(e.message));return b;}));
}
$("reload").onclick=async()=>{
  const id=selectedQuote?.quote_id;
  try{await list();if(id)await show(id);notice("Quotations refreshed.");}
  catch(error){notice(error.message);}
};
async function action(name, extra={}){
  if(documentDirty){notice("Save the document wording before changing this quotation.");return;}
  try{await api("/api/quotes/"+selectedQuote.quote_id+"/"+name,{expected_revision:selectedQuote.revision,...extra});
    await list();await show(selectedQuote.quote_id);notice("Quotation updated.");
  }catch(error){notice(error.message);}
}
function reasonAction(name){const reason=window.prompt("Reason for this action:");if(reason&&reason.trim())action(name,{reason});}
function actionButton(label, callback){const b=el("button",label);b.onclick=callback;return b;}
async function show(id){
  const q=await api("/api/quotes/"+id);selectedQuote=q;clearPdf();documentDirty=false;const panel=$("detail");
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
    const form=el("form"),group=el("select");group.setAttribute("aria-label","Service group");
    [...new Set(q.lines.map(l=>l.service.group))].forEach(g=>{const o=el("option",g);o.value=g;group.append(o);});
    const rate=el("input");rate.type="number";rate.min="0";rate.max="100";rate.step="any";rate.required=true;rate.setAttribute("aria-label","Discount percentage");
    const reason=el("input");reason.required=true;reason.maxLength=1000;reason.setAttribute("aria-label","Discount reason");
    const save=el("input");save.type="checkbox";const saveLabel=el("label");saveLabel.append(save,document.createTextNode(" Also save for future quotations for this customer/group"));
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
    try{
      const response=await fetch("/api/quotes/"+q.quote_id+"/document.pdf?expected_revision="+q.revision+"&draft="+draft,
        {headers:{Authorization:"Bearer "+token}});
      if(!response.ok)await apiResult(response);
      const blob=await response.blob();
      if(selectedQuote?.quote_id!==q.quote_id || selectedQuote?.revision!==q.revision)return;
      clearPdf();pdfUrl=URL.createObjectURL(blob);
      const link=el("a",draft?"Open draft PDF":"Open approved PDF");link.href=pdfUrl;link.target="_blank";link.rel="noopener";
      link.download="quotation-"+q.quote_id+"-v"+q.revision+(draft?"-DRAFT":"")+".pdf";output.replaceChildren(link);
    }catch(error){output.replaceChildren(el("p",error.message));}
  }
  function display(content){
    section.replaceChildren(el("h3","Customer document · Hebrew"));
    section.append(el("p","Scope, exclusions, issue date and terms belong to this saved revision. Engineering approval covers the saved content."));
    const form=el("form");
    function field(label,value,{type="textarea",limit=3000}={}){
      const wrap=el("label",label),input=el(type==="textarea"?"textarea":"input");
      if(type!=="textarea")input.type=type;input.value=value;input.required=true;input.disabled=!editable;
      input.setAttribute("aria-label",label);input.dir=type==="textarea"?"rtl":"ltr";
      if(type==="textarea")input.maxLength=limit;input.oninput=()=>{documentDirty=true;};
      wrap.append(input);form.append(wrap);return input;
    }
    const date=field("Issue date",content.issued_on,{type:"date"});
    const days=field("Validity in days",content.validity_days,{type:"number"});days.min="1";days.max="365";days.step="1";
    const lines=content.lines.map(line=>{
      const scope=field(line.service_code+" · Included scope",line.scope_he,{limit:2000});
      const exclusions=field(line.service_code+" · Exclusions",line.exclusions_he,{limit:2000});
      return {service_code:line.service_code,scope,exclusions};
    });
    const terms=field("Terms and clarifications",content.terms_he);
    if(editable){
      const reason=field("Reason for document revision","",{type:"text"});reason.maxLength=1000;
      const save=el("button","Save document as new revision");save.type="submit";form.append(save);
      form.onsubmit=async event=>{
        event.preventDefault();save.disabled=true;
        try{
          await api("/api/quotes/"+q.quote_id+"/document",{expected_revision:q.revision,reason:reason.value,
            issued_on:date.value,validity_days:Number(days.value),terms_he:terms.value,
            lines:lines.map(line=>({service_code:line.service_code,scope_he:line.scope.value,exclusions_he:line.exclusions.value}))});
          documentDirty=false;await list();await show(q.quote_id);notice("Document saved in a new draft revision. Engineering approval is required.");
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
      try{const content=await api("/api/quotes/"+q.quote_id+"/document-template");display(content);documentDirty=true;}
      catch(error){notice(error.message);}
    }));
  }
  panel.append(section);
}
