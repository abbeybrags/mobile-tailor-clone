import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, ScrollView, ActivityIndicator } from 'react-native';
import { createMeasurement } from '../services';

const AddMeasurementScreen = ({ navigation }) => {
  const [formData, setFormData] = useState({
    name: '',
    chest: '',
    waist: '',
    hips: '',
    shoulder_width: '',
    arm_length: '',
    leg_length: '',
    neck: '',
    sleeve_length: '',
    inseam: '',
    outseam: '',
    bicep: '',
    thigh: '',
    calf: ''
  });
  const [loading, setLoading] = useState(false);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async () => {
    if (!formData.name) {
      Alert.alert('Error', 'Please enter a measurement name');
      return;
    }

    // Convert numeric fields to numbers
    const numericData = {};
    Object.keys(formData).forEach(key => {
      numericData[key] = key === 'name' ? formData[key] : formData[key] ? parseFloat(formData[key]) : null;
    });

    setLoading(true);
    try {
      await createMeasurement(numericData);
      Alert.alert('Success', 'Measurement created successfully');
      navigation.goBack();
    } catch (error) {
      Alert.alert('Error', 'Failed to create measurement');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Add New Measurement</Text>
      </View>

      <View style={styles.form}>
        <TextInput
          style={styles.input}
          placeholder="Measurement Name (e.g., My Body Measurements)"
          value={formData.name}
          onChangeText={(value) => handleInputChange('name', value)}
        />

        <Text style={styles.sectionTitle}>Upper Body</Text>
        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Chest (cm)"
            keyboardType="numeric"
            value={formData.chest}
            onChangeText={(value) => handleInputChange('chest', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Waist (cm)"
            keyboardType="numeric"
            value={formData.waist}
            onChangeText={(value) => handleInputChange('waist', value)}
          />
        </View>

        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Hips (cm)"
            keyboardType="numeric"
            value={formData.hips}
            onChangeText={(value) => handleInputChange('hips', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Shoulder Width (cm)"
            keyboardType="numeric"
            value={formData.shoulder_width}
            onChangeText={(value) => handleInputChange('shoulder_width', value)}
          />
        </View>

        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Arm Length (cm)"
            keyboardType="numeric"
            value={formData.arm_length}
            onChangeText={(value) => handleInputChange('arm_length', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Neck (cm)"
            keyboardType="numeric"
            value={formData.neck}
            onChangeText={(value) => handleInputChange('neck', value)}
          />
        </View>

        <Text style={styles.sectionTitle}>Lower Body</Text>
        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Leg Length (cm)"
            keyboardType="numeric"
            value={formData.leg_length}
            onChangeText={(value) => handleInputChange('leg_length', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Sleeve Length (cm)"
            keyboardType="numeric"
            value={formData.sleeve_length}
            onChangeText={(value) => handleInputChange('sleeve_length', value)}
          />
        </View>

        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Inseam (cm)"
            keyboardType="numeric"
            value={formData.inseam}
            onChangeText={(value) => handleInputChange('inseam', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Outseam (cm)"
            keyboardType="numeric"
            value={formData.outseam}
            onChangeText={(value) => handleInputChange('outseam', value)}
          />
        </View>

        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Bicep (cm)"
            keyboardType="numeric"
            value={formData.bicep}
            onChangeText={(value) => handleInputChange('bicep', value)}
          />
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Thigh (cm)"
            keyboardType="numeric"
            value={formData.thigh}
            onChangeText={(value) => handleInputChange('thigh', value)}
          />
        </View>

        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput]}
            placeholder="Calf (cm)"
            keyboardType="numeric"
            value={formData.calf}
            onChangeText={(value) => handleInputChange('calf', value)}
          />
          <View style={[styles.input, styles.halfInput, styles.placeholder]} />
        </View>

        <TouchableOpacity 
          style={styles.button}
          onPress={handleSubmit}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Save Measurement</Text>
          )}
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    backgroundColor: '#fff',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
  },
  form: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 15,
    marginTop: 20,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 15,
    gap: 10,
  },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 15,
    fontSize: 16,
  },
  halfInput: {
    flex: 1,
  },
  placeholder: {
    backgroundColor: 'transparent',
    borderColor: 'transparent',
  },
  button: {
    backgroundColor: '#007AFF',
    height: 50,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 30,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});

export default AddMeasurementScreen;
