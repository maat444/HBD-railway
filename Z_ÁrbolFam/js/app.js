import { FamilyTree } from './controllers/FamilyTree.js';

document.addEventListener('DOMContentLoaded', () => {
    const familyTree = new FamilyTree('tree-container');

    // Inicializar la aplicación
    familyTree.initialize();

    // Manejar el formulario para agregar/editar personas
    const form = document.getElementById('person-form');
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        familyTree.handleFormSubmit();
    });
});
