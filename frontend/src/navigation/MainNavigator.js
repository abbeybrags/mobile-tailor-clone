import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import DashboardScreen from '../screens/DashboardScreen';
import MeasurementsScreen from '../screens/MeasurementsScreen';
import AddMeasurementScreen from '../screens/AddMeasurementScreen';
import EditMeasurementScreen from '../screens/EditMeasurementScreen';
import GarmentsScreen from '../screens/GarmentsScreen';
import ProfileScreen from '../screens/ProfileScreen';
import { Ionicons } from '@expo/vector-icons';

const Tab = createBottomTabNavigator();
const Stack = createStackNavigator();

const MeasurementsStack = () => {
  return (
    <Stack.Navigator>
      <Stack.Screen 
        name="MeasurementsList" 
        component={MeasurementsScreen} 
        options={{ headerShown: false }}
      />
      <Stack.Screen 
        name="AddMeasurement" 
        component={AddMeasurementScreen} 
        options={{ title: 'Add Measurement' }}
      />
      <Stack.Screen 
        name="EditMeasurement" 
        component={EditMeasurementScreen} 
        options={{ title: 'Edit Measurement' }}
      />
    </Stack.Navigator>
  );
};

const MainTabs = () => {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused, color, size }) => {
          let iconName;

          if (route.name === 'Dashboard') {
            iconName = focused ? 'home' : 'home-outline';
          } else if (route.name === 'Measurements') {
            iconName = focused ? 'body' : 'body-outline';
          } else if (route.name === 'Garments') {
            iconName = focused ? 'shirt' : 'shirt-outline';
          } else if (route.name === 'Profile') {
            iconName = focused ? 'person' : 'person-outline';
          }

          return <Ionicons name={iconName} size={size} color={color} />;
        },
        tabBarActiveTintColor: '#007AFF',
        tabBarInactiveTintColor: 'gray',
        headerShown: false,
      })}
    >
      <Tab.Screen name="Dashboard" component={DashboardScreen} />
      <Tab.Screen name="Measurements" component={MeasurementsStack} />
      <Tab.Screen name="Garments" component={GarmentsScreen} />
      <Tab.Screen name="Profile" component={ProfileScreen} />
    </Tab.Navigator>
  );
};

const MainNavigator = () => {
  return (
    <Stack.Navigator screenOptions={{ headerShown: false }}>
      <Stack.Screen name="MainTabs" component={MainTabs} />
    </Stack.Navigator>
  );
};

export default MainNavigator;
