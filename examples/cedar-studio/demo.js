/* Fictional, local-only interaction preview. No networking or storage. */
const dialog=document.querySelector('[data-project-dialog]');
document.querySelectorAll('[data-open-project]').forEach(button=>button.addEventListener('click',()=>{dialog.querySelector('form').reset();dialog.querySelector('[data-project-status]').hidden=true;dialog.showModal();}));
document.querySelectorAll('[data-close-project]').forEach(button=>button.addEventListener('click',()=>dialog.close()));
document.querySelector('[data-new-project-form]')?.addEventListener('submit',event=>{event.preventDefault();const status=dialog.querySelector('[data-project-status]');status.textContent='Preview ready. This fictional demo does not create or save a project.';status.hidden=false;});
document.querySelector('[data-settings-form]')?.addEventListener('submit',event=>{event.preventDefault();const status=document.querySelector('[data-settings-status]');status.textContent='Preview updated. This fictional demo does not save settings.';status.hidden=false;});
document.querySelector('[data-settings-form]')?.addEventListener('reset',()=>{document.querySelector('[data-settings-status]').hidden=true;});
document.querySelector('[data-go-projects]')?.addEventListener('click',()=>{location.href='projects.html';});
document.querySelector('[data-preview-statement]')?.addEventListener('click',()=>{const status=document.querySelector('[data-page-status]');status.textContent='Statement preview only. No file, payment or external request was created.';status.hidden=false;status.scrollIntoView({block:'nearest'});});
const search=document.querySelector('[data-project-search]'),filter=document.querySelector('[data-project-filter]');
function filterProjects(){const query=search.value.trim().toLowerCase(),status=filter.value,rows=[...document.querySelectorAll('[data-project-row]')];let visible=0;for(const row of rows){const matches=(!query||row.textContent.toLowerCase().includes(query))&&(status==='all'||row.dataset.status===status);row.hidden=!matches;if(matches)visible++;}document.querySelector('[data-project-count]').textContent=visible+' '+(visible===1?'project':'projects');document.querySelector('[data-empty-projects]').hidden=visible!==0;}
search?.addEventListener('input',filterProjects);filter?.addEventListener('change',filterProjects);
