document.addEventListener('DOMContentLoaded', function(){
  // toggle Add Supplier form
  var toggleAdd = document.getElementById('toggleAddSupplier');
  if(toggleAdd){
    toggleAdd.addEventListener('click', function(){
      var f = document.getElementById('addSupplierForm');
      if(!f) return;
      f.style.display = (f.style.display === 'none' || f.style.display === '') ? 'block' : 'none';
    });

    // If server-side validation returned errors, open the form
    if(window._supplierEval_openAddOnErrors){
      var f = document.getElementById('addSupplierForm'); if(f) f.style.display = 'block';
    }
  }

  document.querySelectorAll('[data-toggle-form]').forEach(function(btn){
    btn.addEventListener('click', function(){
      var id = btn.getAttribute('data-toggle-form');
      var form = document.getElementById(id);
      if(!form) return;
      form.classList.toggle('active');
      // scroll into view when opened
      if(form.classList.contains('active')) form.scrollIntoView({behavior:'smooth', block:'center'});
    });
  });
});
