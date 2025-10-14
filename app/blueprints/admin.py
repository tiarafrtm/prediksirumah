import uuid
import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from app.models import PropertyRepository
from app.services.ml_service import ml_service
import re

def _parse_price(price_str):
    """Parse price string with robust regex to remove all non-digits"""
    if not price_str:
        return None
    try:
        # Remove all non-digit characters using regex
        cleaned = re.sub(r"[^0-9]", "", str(price_str))
        return int(cleaned) if cleaned else None
    except (ValueError, AttributeError):
        return None

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
def admin_panel():
    """Admin panel dashboard"""
    properties = PropertyRepository.load_properties()
    
    # Calculate statistics
    stats = {
        'total_properties': len(properties),
        'min_price': 0,
        'max_price': 0
    }
    
    # Get properties with valid prices
    priced_properties = [p for p in properties if p.get('harga')]
    
    if priced_properties:
        prices = [p['harga'] for p in priced_properties]
        stats['min_price'] = min(prices)
        stats['max_price'] = max(prices)
    
    # Get recent properties (last 10 added - reverse order to show newest first)
    recent_properties = list(reversed(properties[-10:]))
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_properties=recent_properties)

@admin_bp.route('/properties')
def properties():
    """Properties management page"""
    all_properties = PropertyRepository.load_properties()
    
    # Get filter parameters
    search_query = request.args.get('search', '').lower().strip()
    kecamatan_filter = request.args.get('kecamatan', '').strip()
    
    # Filter properties
    filtered_properties = all_properties
    
    if search_query:
        filtered_properties = [
            p for p in filtered_properties
            if search_query in (p.get('judul_properti', '') or '').lower()
            or search_query in (p.get('alamat', '') or '').lower()
            or search_query in (p.get('kota', '') or '').lower()
            or search_query in (p.get('kelurahan', '') or '').lower()
            or search_query in (p.get('kecamatan', '') or '').lower()
        ]
    
    if kecamatan_filter:
        filtered_properties = [
            p for p in filtered_properties
            if p.get('kecamatan', '') == kecamatan_filter
        ]
    
    return render_template('admin/properties.html', properties=filtered_properties)

@admin_bp.route('/add_property', methods=['POST'])
def add_property():
    """Add new property"""
    try:
        # Handle multiple file uploads
        image_filenames = []
        if 'images' in request.files:
            files = request.files.getlist('images')
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    image_filename = f"{uuid.uuid4()}_{filename}"
                    file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename))
                    image_filenames.append(image_filename)
        
        # Backward compatibility: check for single image upload
        if 'image' in request.files and not image_filenames:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                image_filename = f"{uuid.uuid4()}_{filename}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename))
                image_filenames.append(image_filename)

        # Create property data
        property_data = {
            'id': str(uuid.uuid4()),
            'judul_properti': request.form.get('judul_properti'),
            'kelurahan': request.form.get('kelurahan'),
            'kecamatan': request.form.get('kecamatan'),
            'alamat': request.form.get('alamat'),
            'deskripsi': request.form.get('deskripsi', ''),
            'luas_tanah': int(request.form.get('luas_tanah') or 0),
            'luas_bangunan': int(request.form.get('luas_bangunan') or 0),
            'kamar_tidur': int(request.form.get('kamar_tidur') or 2),
            'kamar_mandi': int(request.form.get('kamar_mandi') or 1),
            'carport': int(request.form.get('carport', 0) or 0),
            'tahun_dibangun': int(request.form.get('tahun_dibangun') or 2020),
            'lantai': int(request.form.get('lantai', 1) or 1),
            'kota': request.form.get('kota'),
            'harga': _parse_price(request.form.get('harga')),
            'latitude': float(request.form.get('latitude') or 0) if request.form.get('latitude') else None,
            'longitude': float(request.form.get('longitude') or 0) if request.form.get('longitude') else None,
            'jarak_sekolah': float(request.form.get('jarak_sekolah', 1000) or 1000),
            'jarak_rs': float(request.form.get('jarak_rs', 2000) or 2000),
            'jarak_pasar': float(request.form.get('jarak_pasar', 1500) or 1500),
            'jenis_jalan': request.form.get('jenis_jalan'),
            'kondisi': request.form.get('kondisi'),
            'sertifikat': request.form.get('sertifikat'),
            'nama_penjual': request.form.get('nama_penjual', ''),
            'nomor_penjual': request.form.get('nomor_penjual', ''),
            'images': image_filenames,
            'image': image_filenames[0] if image_filenames else None,  # Backward compatibility
            'created_at': datetime.now().isoformat(),
            'status': 'available'
        }

        # Save property
        PropertyRepository.add_property(property_data)

        # Retrain ML model with new data
        ml_service.train_model()

        flash('Property added successfully!')

    except Exception as e:
        flash(f'Error adding property: {str(e)}')

    return redirect(url_for('admin.admin_panel'))

@admin_bp.route('/edit_property/<property_id>')
def edit_property(property_id):
    """Show edit property form"""
    property_data = PropertyRepository.get_property_by_id(property_id)
    if not property_data:
        flash('Property not found')
        return redirect(url_for('admin.admin_panel'))

    return render_template('admin/edit_property.html', property=property_data)

@admin_bp.route('/update_property/<property_id>', methods=['POST'])
def update_property(property_id):
    """Update existing property"""
    try:
        property_data = PropertyRepository.get_property_by_id(property_id)
        if not property_data:
            flash('Property not found')
            return redirect(url_for('admin.admin_panel'))

        # Handle multiple file uploads
        existing_images = property_data.get('images', [])
        if not existing_images and property_data.get('image'):
            # Convert old single image to array format
            existing_images = [property_data.get('image')]
        
        image_filenames = existing_images.copy()  # Keep existing images by default
        
        if 'images' in request.files:
            files = request.files.getlist('images')
            new_images = []
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    image_filename = f"{uuid.uuid4()}_{filename}"
                    file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename))
                    new_images.append(image_filename)
            
            # If new images uploaded, replace all images
            if new_images:
                image_filenames = new_images
        
        # Backward compatibility: check for single image upload
        elif 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                image_filename = f"{uuid.uuid4()}_{filename}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename))
                image_filenames = [image_filename]

        # Create updated property data
        updated_data = {
            'judul_properti': request.form.get('judul_properti'),
            'kelurahan': request.form.get('kelurahan'),
            'kecamatan': request.form.get('kecamatan'),
            'alamat': request.form.get('alamat'),
            'deskripsi': request.form.get('deskripsi', ''),
            'luas_tanah': int(request.form.get('luas_tanah') or 0),
            'luas_bangunan': int(request.form.get('luas_bangunan') or 0),
            'kamar_tidur': int(request.form.get('kamar_tidur') or 2),
            'kamar_mandi': int(request.form.get('kamar_mandi') or 1),
            'carport': int(request.form.get('carport', 0) or 0),
            'tahun_dibangun': int(request.form.get('tahun_dibangun') or 2020),
            'lantai': int(request.form.get('lantai', 1) or 1),
            'kota': request.form.get('kota'),
            'harga': _parse_price(request.form.get('harga')),
            'latitude': float(request.form.get('latitude') or 0) if request.form.get('latitude') else None,
            'longitude': float(request.form.get('longitude') or 0) if request.form.get('longitude') else None,
            'jarak_sekolah': float(request.form.get('jarak_sekolah', 1000) or 1000),
            'jarak_rs': float(request.form.get('jarak_rs', 2000) or 2000),
            'jarak_pasar': float(request.form.get('jarak_pasar', 1500) or 1500),
            'jenis_jalan': request.form.get('jenis_jalan'),
            'kondisi': request.form.get('kondisi'),
            'sertifikat': request.form.get('sertifikat'),
            'nama_penjual': request.form.get('nama_penjual', ''),
            'nomor_penjual': request.form.get('nomor_penjual', ''),
            'images': image_filenames,
            'image': image_filenames[0] if image_filenames else None,  # Backward compatibility
            'status': request.form.get('status', 'available')
        }

        # Update property
        if PropertyRepository.update_property(property_id, updated_data):
            # Retrain ML model with updated data
            ml_service.train_model()
            flash('Property updated successfully!')
        else:
            flash('Failed to update property')

    except Exception as e:
        flash(f'Error updating property: {str(e)}')

    return redirect(url_for('main.property_detail', property_id=property_id))

@admin_bp.route('/delete_property/<property_id>')
def delete_property(property_id):
    """Delete property"""
    if PropertyRepository.delete_property(property_id):
        # Retrain model
        ml_service.train_model()
        flash('Property deleted successfully!')
    else:
        flash('Property not found')

    return redirect(url_for('admin.admin_panel'))



@admin_bp.route('/settings')
def settings():
    """Admin settings page"""
    return render_template('admin/settings.html')

@admin_bp.route('/ml-prediction')
def ml_prediction():
    """ML Prediction Analytics page"""
    # Get model metrics
    metrics = ml_service.get_model_metrics()
    
    if metrics is None:
        flash('Belum ada cukup data untuk menampilkan metrik model. Minimal 5 properti diperlukan.', 'warning')
        metrics = {
            'accuracy': 0,
            'r2_score': 0,
            'mae': 0,
            'feature_importance': [],
            'total_properties': 0
        }
    
    return render_template('admin/ml_prediction.html', metrics=metrics)