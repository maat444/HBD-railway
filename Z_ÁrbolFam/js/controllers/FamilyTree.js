import { Person } from '../models/Person.js';

export class FamilyTree {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.formContainer = document.getElementById('form-container');
        this.form = document.getElementById('person-form');
        this.data = [];
        this.selectedNodeId = null;
        this.editingPersonId = null;
    }

    initialize() {
        this.load();
        if (this.data.length === 0) {
            // Si no hay datos, pedir crear el nodo raíz (padre/madre)
            this.showForm();
        } else {
            this.render();
        }
    }

    showForm(nodeId = null, editPersonId = null) {
        this.selectedNodeId = nodeId;
        this.editingPersonId = editPersonId;
        this.formContainer.classList.remove('hidden');
        // Limpiar formulario
        this.form.reset();

        if (editPersonId) {
            // Rellenar el formulario con los datos de la persona a editar
            const person = this.data.find(p => p.id === editPersonId);
            if (person) {
                this.form.querySelector('#name').value = person.name;
                this.form.querySelector('#birthYear').value = person.birthYear;
                this.form.querySelector('#comments').value = person.comments;
            }
        }
    }

    hideForm() {
        this.formContainer.classList.add('hidden');
        this.editingPersonId = null;
    }

    handleFormSubmit() {
        const name = this.form.querySelector('#name').value.trim();
        const birthYear = this.form.querySelector('#birthYear').value.trim();
        const comments = this.form.querySelector('#comments').value.trim();

        if (!name || !birthYear) return;

        if (this.editingPersonId) {
            // Editar persona existente
            const person = this.data.find(p => p.id === this.editingPersonId);
            if (person) {
                person.name = name;
                person.birthYear = birthYear;
                person.comments = comments;
            }
        } else {
            const newPerson = new Person(
                Date.now().toString(),
                name,
                birthYear,
                comments
            );

            if (this.selectedNodeId) {
                // Agregar como hijo del nodo seleccionado
                const parent = this.data.find(p => p.id === this.selectedNodeId);
                if (parent) {
                    parent.children.push(newPerson.id);
                }
            }
            this.data.push(newPerson);
        }
        this.save();
        this.hideForm();
        this.render();
    }

    render() {
        this.container.innerHTML = '';
        if (this.data.length === 0) {
            this.container.innerHTML = '<p>No hay personas en el árbol. Agrega la primera persona.</p>';
            return;
        }
        // Renderizar nodos raíz (sin padres)
        const roots = this.data.filter(p => !this.data.some(other => other.children.includes(p.id)));
        const treeLevel = document.createElement('div');
        treeLevel.className = 'tree-level';
        roots.forEach(root => {
            this.renderNode(root, treeLevel);
        });
        this.container.appendChild(treeLevel);
    }

    renderNode(person, parentElem) {
        const nodeElem = document.createElement('div');
        nodeElem.className = 'node';
        nodeElem.innerHTML = `
            <strong>${person.name}</strong><br>
            <small>${person.birthYear}</small><br>
            <em>${person.comments || ''}</em><br>
            <button class="add-child-btn" data-id="${person.id}">Agregar hijo/a</button>
            <button class="edit-person-btn" data-id="${person.id}">Editar</button>
        `;
        parentElem.appendChild(nodeElem);

        // Renderizar hijos con conectores visuales
        if (person.children && person.children.length > 0) {
            const connector = document.createElement('div');
            connector.className = 'connector';
            nodeElem.appendChild(connector);

            const childrenContainer = document.createElement('div');
            childrenContainer.className = 'children-container';
            person.children.forEach(childId => {
                const child = this.data.find(p => p.id === childId);
                if (child) {
                    this.renderNode(child, childrenContainer);
                }
            });
            parentElem.appendChild(childrenContainer);
        }

        nodeElem.querySelector('.add-child-btn').onclick = () => {
            this.showForm(person.id);
        };
        nodeElem.querySelector('.edit-person-btn').onclick = () => {
            this.showForm(null, person.id);
        };
    }

    save() {
        localStorage.setItem('familyTreeData', JSON.stringify(this.data));
    }

    load() {
        const raw = localStorage.getItem('familyTreeData');
        if (raw) {
            const arr = JSON.parse(raw);
            // Reconstruir instancias de Person
            this.data = arr.map(obj => Object.assign(new Person(), obj));
        }
    }
}
